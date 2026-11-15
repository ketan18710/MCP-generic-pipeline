#!/usr/bin/env python3
"""MoveOps universe loader (adapted from packs/starpm/tools/load_universe.py) (stdlib only): git export -> PostgreSQL 16 base -> seeded task copies.

  python3 packs/moveops/tools/load_universe.py                    # export (if missing) + build + verify the base
  python3 packs/moveops/tools/load_universe.py --force            # re-export and rebuild the base
  python3 packs/moveops/tools/load_universe.py --seed <file.sql>  # base copy + seed -> moveops_2026_04_26_s<sha8>
  python3 packs/moveops/tools/load_universe.py --task <task>      # assemble the task's seed from git, then --seed it
  python3 packs/moveops/tools/load_universe.py --status

Source (read only): `git -C <repo> show moveops-main:<path>`; the repo's working tree is never touched.
- Universe: moveops-main:MoveOps_Base_Universe/ -> packs/moveops/universe/data/MoveOps_Base_Universe/ (+ SOURCE.json).
- Rows: the combined dump Data/MoveOps_Base_Universe_Complete_Data.json (1,705 rows), loaded as is (its row_data keeps
  the platform text form). The per-table files are NOT a clean base: they hold one task's seed (6a44223e...f0da: +2
  airtable records, +3 emails, +2 invoices, +1 engagement, +1 issue, +1 comment, +1 slack message, 19 linear users
  re-timestamped), so they are reported but not a pass condition.
- Schema: 7_Universe_Schema.json in MoveOps' own form (no defaults, no positions, nullable as a boolean); calendar.events,
  email.jmap_emails, email.mailboxes, email.threads and public._changelog are listed with NO columns. _changelog takes
  the platform export's keys; the four service tables are created column-less (no base rows, no inject touches them).
- Changelog triggers, seeds and --task assembly are StarPM's, unchanged. Only moveops_* databases are created or dropped.
"""
import argparse, hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
DATA = os.path.join(PACK, "universe", "data")
UNI = os.path.join(DATA, "MoveOps_Base_Universe")
SEEDS = os.path.join(DATA, "seeds")
ROWCOUNTS = None  # MoveOps: no recon row-count file; the combined dump is the reference
REPO = os.path.expanduser("~/Desktop/Personal/MCP_Eval_V3")
UNI_PATH = "MoveOps_Base_Universe"
TASKS_PATH = "Previous_Tasks/moveops"
BASE_DB = "moveops_2026_04_26"
PG = {"host": os.path.expanduser("~/.hg_localdb/sock"), "port": "54316", "user": "postgres",
      "bin": "/opt/homebrew/opt/postgresql@16/bin"}
PK_OVERRIDE = {}
TASK_REFS = {}
DEFAULT_REF = "moveops-main"


# ---------------------------------------------------------------- git (read only)
def git_show(ref, path, binary=False):
    p = subprocess.run(["git", "-C", REPO, "show", f"{ref}:{path}"], capture_output=True)
    if p.returncode != 0:
        return None
    return p.stdout if binary else p.stdout.decode("utf-8")


def git_ls(ref, path):
    p = subprocess.run(["git", "-C", REPO, "ls-tree", "-r", ref, path], capture_output=True, text=True, check=True)
    out = []
    for line in p.stdout.splitlines():
        meta, name = line.split("\t", 1)
        out.append((meta.split()[2], name))
    return out


def export(ref):
    sha = subprocess.run(["git", "-C", REPO, "rev-parse", ref], capture_output=True, text=True, check=True).stdout.strip()
    files = git_ls(ref, UNI_PATH)
    for blob, name in files:
        dst = os.path.join(DATA, name)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "wb") as f:
            f.write(git_show(ref, name, binary=True))
    src = {"repo": REPO, "ref": ref, "commit": sha, "path": UNI_PATH, "files": {n[len(UNI_PATH) + 1:]: b for b, n in files}}
    json.dump(src, open(os.path.join(UNI, "SOURCE.json"), "w"), indent=1)
    print(f"export: {len(files)} files from {ref} @ {sha[:7]} -> {os.path.relpath(UNI, PACK)}")


# ---------------------------------------------------------------- psql
def env():
    e = dict(os.environ)
    e.update(PGHOST=PG["host"], PGPORT=PG["port"], PGUSER=PG["user"])
    return e


def psql(db, sql=None, file=None, stdin=None, check=True, single=False):
    cmd = [f"{PG['bin']}/psql", "-X", "-q", "-At", "-v", "ON_ERROR_STOP=1", "-d", db]
    if single:
        cmd.append("--single-transaction")
    cmd += ["-c", sql] if sql is not None else ["-f", file]
    p = subprocess.run(cmd, input=stdin, capture_output=True, text=True, env=env())
    if check and p.returncode != 0:
        raise SystemExit(f"psql {db} failed:\n{p.stderr.strip()[-3000:]}")
    return p


def db_exists(db):
    return psql("postgres", f"SELECT 1 FROM pg_database WHERE datname = '{db}'").stdout.strip() == "1"


def guard(db):
    if not re.fullmatch(r"moveops_[a-z0-9_]+", db):
        raise SystemExit(f"refusing to touch database {db!r}: only moveops_* databases are managed here")


def dropdb(db):
    guard(db)
    subprocess.run([f"{PG['bin']}/dropdb", "--if-exists", "--force", db], check=True, env=env(), capture_output=True)


def createdb(db, template=None):
    guard(db)
    cmd = [f"{PG['bin']}/createdb"] + (["-T", template] if template else []) + [db]
    p = subprocess.run(cmd, capture_output=True, text=True, env=env())
    if p.returncode:
        raise SystemExit(f"createdb {db}: {p.stderr.strip()}")


# ---------------------------------------------------------------- schema
def qi(s):
    return '"' + s.replace('"', '""') + '"'


# Tables the MoveOps schema file lists with no columns. public._changelog takes the platform's export keys (4_Changelog.json);
# the four empty service tables stay column-less (no base rows, no inject touches them).
CHANGELOG_COLS = [("id", "bigint", "nextval('public._changelog_id_seq'::regclass)", "NO"), ("schema_name", "text", None, "YES"),
                  ("table_name", "text", None, "YES"), ("operation", "text", None, "YES"), ("row_id", "text", None, "YES"),
                  ("summary", "text", None, "YES"), ("changed_fields", "jsonb", None, "YES"),
                  ("timestamp", "timestamp with time zone", "now()", "YES")]


def load_schema():
    """7_Universe_Schema.json ({"schemas": [{name, tables: [{name, columns: [{name, type, nullable}]}]}]}) in the StarPM
    loader's form ([{table_schema, table_name, columns: [{column, type, default, nullable, position}]}])."""
    raw = json.load(open(os.path.join(UNI, "7_Universe_Schema.json")))
    out = []
    for sc in raw["schemas"]:
        for t in sc["tables"]:
            cols = [{"column": c["name"], "type": c["type"], "default": None, "nullable": "YES",  # MoveOps: the file's nullable=false is not enforced
                     # by the platform (task ...f708's inject and changelog store NULL in crm_companies.zip); keys stay NOT NULL

                     "position": i + 1} for i, c in enumerate(t["columns"])]
            if (sc["name"], t["name"]) == ("public", "_changelog") and not cols:
                cols = [{"column": n, "type": ty, "default": d, "nullable": nl, "position": i + 1}
                        for i, (n, ty, d, nl) in enumerate(CHANGELOG_COLS)]
            out.append({"table_schema": sc["name"], "table_name": t["name"], "columns": cols})
    # The schema file says integer for money columns that hold decimals in the dump (quickbooks Balance, TotalAmt...):
    # such a column becomes numeric, so every dump value loads and to_jsonb gives it back unchanged.
    frac = set()
    for r in json.load(open(os.path.join(UNI, "Data", "MoveOps_Base_Universe_Complete_Data.json"))):
        for k, v in json.loads(r["row_data"]).items():
            if isinstance(v, float) and not v.is_integer():
                frac.add((r["source"], k))
    for t in out:
        for c in t["columns"]:
            if c["type"] == "integer" and (f"{t['table_schema']}.{t['table_name']}", c["column"]) in frac:
                c["type"] = "numeric"
                NUMERIC_FIXES.append(f"{t['table_schema']}.{t['table_name']}.{c['column']}")
    return out


NUMERIC_FIXES = []


def pk_map():
    pk = json.load(open(os.path.join(UNI, "universe.json")))["pk_fields"]
    out = {k: ([v] if isinstance(v, str) else v) for k, v in pk.items() if v}
    out.update(PK_OVERRIDE)
    return out


def ddl(schema):
    pks = pk_map()
    seqs, out = set(), []
    for t in schema:
        for c in t["columns"]:
            m = re.match(r"nextval\('([^']+)'::regclass\)", c["default"] or "")
            if m:
                seqs.add(m.group(1))
    out += [f"CREATE SCHEMA IF NOT EXISTS {qi(s)};" for s in sorted({t['table_schema'] for t in schema} | {s.split('.')[0] for s in seqs})]
    out += [f"CREATE SEQUENCE {s};" for s in sorted(seqs)]
    for t in schema:
        full = f"{t['table_schema']}.{t['table_name']}"
        cols = []
        for c in sorted(t["columns"], key=lambda c: c["position"]):
            s = f"{qi(c['column'])} {c['type']}"
            if c["default"] is not None:
                s += f" DEFAULT {c['default']}"
            if c["nullable"] == "NO":
                s += " NOT NULL"
            cols.append(s)
        if pks.get(full) and t["columns"]:  # MoveOps: column-less tables get no key
            cols.append("PRIMARY KEY (" + ", ".join(qi(k) for k in pks[full]) + ")")
        out.append(f"CREATE TABLE {qi(t['table_schema'])}.{qi(t['table_name'])} (\n  " + ",\n  ".join(cols) + "\n);")
    return out, sorted(seqs)


CHANGELOG_TRIGGER = r"""
CREATE OR REPLACE FUNCTION public._changelog_capture() RETURNS trigger LANGUAGE plpgsql AS $f$
DECLARE pk text[] := TG_ARGV; r jsonb; o jsonb; rid text; cf jsonb := '{}'::jsonb; k text;
BEGIN
  IF TG_OP = 'DELETE' THEN r := to_jsonb(OLD); ELSE r := to_jsonb(NEW); END IF;
  IF array_length(pk, 1) = 1 THEN rid := r ->> pk[1];
  ELSE rid := (SELECT jsonb_object_agg(x, r -> x) FROM unnest(pk) x)::text; END IF;
  IF TG_OP = 'UPDATE' THEN
    o := to_jsonb(OLD);
    FOR k IN SELECT jsonb_object_keys(r) LOOP
      IF (o -> k) IS DISTINCT FROM (r -> k) THEN
        cf := cf || jsonb_build_object(k, jsonb_build_object('old', o -> k, 'new', r -> k));
      END IF;
    END LOOP;
    IF cf = '{}'::jsonb THEN RETURN NEW; END IF;
  ELSE cf := r; END IF;
  INSERT INTO public._changelog (schema_name, table_name, operation, row_id, summary, changed_fields)
  VALUES (TG_TABLE_SCHEMA, TG_TABLE_NAME, TG_OP, rid,
          CASE TG_OP WHEN 'INSERT' THEN 'Inserted: ' WHEN 'DELETE' THEN 'Deleted: ' ELSE 'fields: ' END || left(cf::text, 200),
          cf);
  IF TG_OP = 'DELETE' THEN RETURN OLD; END IF;
  RETURN NEW;
END $f$;
"""


def triggers(schema):
    pks = pk_map()
    out = [CHANGELOG_TRIGGER]
    for t in schema:
        full = f"{t['table_schema']}.{t['table_name']}"
        if full == "public._changelog" or not pks.get(full) or not t["columns"]:
            continue
        args = ", ".join("'" + k + "'" for k in pks[full])
        out.append(f"CREATE TRIGGER _changelog_capture AFTER INSERT OR UPDATE OR DELETE ON {qi(t['table_schema'])}.{qi(t['table_name'])} "
                   f"FOR EACH ROW EXECUTE FUNCTION public._changelog_capture({args});")
    return out


# ---------------------------------------------------------------- rows
def deep(v):
    """Parse nested JSON text recursively (the combined dump's normalisation)."""
    if isinstance(v, str):
        t = v.strip()
        if t[:1] in "[{":
            try:
                return deep(json.loads(t))
            except ValueError:
                return v
        return v
    if isinstance(v, dict):
        return {k: deep(x) for k, x in v.items()}
    if isinstance(v, list):
        return [deep(x) for x in v]
    return v


def key(v):
    return json.dumps(deep(v), sort_keys=True, ensure_ascii=False)


def per_table(root, t):
    f = os.path.join(root, t["table_schema"], t["table_name"] + ".json")
    if not os.path.exists(f):
        return []
    return [json.loads(r["row_data"]) if isinstance(r, dict) and isinstance(r.get("row_data"), str) else r
            for r in json.load(open(f))]


def base_rows(schema):
    """{table: [row]}: the combined dump's rows as they are. MoveOps' combined dump keeps the platform text form (no nested
    JSON is parsed), so StarPM's text-donor step is not needed; the per-table files hold task 6a44223e...f0da's seed."""
    out, stats = {f"{t['table_schema']}.{t['table_name']}": [] for t in schema}, {"combined_dump": 0}
    for r in json.load(open(os.path.join(UNI, "Data", "MoveOps_Base_Universe_Complete_Data.json"))):
        out.setdefault(r["source"], []).append(json.loads(r["row_data"]))
        stats["combined_dump"] += 1
    return out, stats


def copy_escape(s):
    return s.replace("\\", "\\\\").replace("\t", "\\t").replace("\n", "\\n").replace("\r", "\\r")


def build_base(db, force):
    guard(db)
    if db_exists(db):
        if not force:
            print(f"base: {db} exists (use --force to rebuild)")
            return
        dropdb(db)
    schema = load_schema()
    createdb(db)
    psql(db, f"ALTER DATABASE {db} SET timezone TO 'UTC';")
    stmts, seqs = ddl(schema)
    psql(db, "\n".join(stmts), single=True)
    lines, files = [], {}
    rows_by_table, stats = base_rows(schema)
    print(f"rows: {stats['combined_dump']} from the combined dump")
    for full, rows in rows_by_table.items():
        files[full] = len(rows)
        for r in rows:
            lines.append(full + "\t" + copy_escape(json.dumps(r, ensure_ascii=False)))
    psql(db, "CREATE TABLE public._load_stage (source text NOT NULL, row_data jsonb NOT NULL);")
    psql(db, "COPY public._load_stage (source, row_data) FROM STDIN", stdin="\n".join(lines) + "\n")
    ins = []
    for t in schema:
        full = f"{t['table_schema']}.{t['table_name']}"
        tq = f"{qi(t['table_schema'])}.{qi(t['table_name'])}"
        ins.append(f"INSERT INTO {tq} SELECT r.* FROM public._load_stage s, jsonb_populate_record(NULL::{tq}, s.row_data) r "
                   f"WHERE s.source = '{full}';")
    for s in seqs:  # sequences follow the loaded ids, as on the platform
        tbl = s.rsplit("_id_seq", 1)[0].replace("agent_env_internal.", "public.")
        ins.append(f"SELECT setval('{s}', GREATEST(1, (SELECT COALESCE(max(id), 0) FROM {tbl})), "
                   f"(SELECT count(*) > 0 FROM {tbl}));")
    psql(db, "\n".join(ins), single=True)
    verify(db, schema, files)
    psql(db, "DROP TABLE public._load_stage;")
    psql(db, "\n".join(triggers(schema)), single=True)
    psql(db, f"COMMENT ON DATABASE {db} IS 'MoveOps base universe 2026-04-26 from {source_tag()}; built by packs/moveops/tools/load_universe.py';")
    print(f"base: {db} built; changelog triggers on {len(triggers(schema)) - 1} tables")


def source_tag():
    try:
        s = json.load(open(os.path.join(UNI, "SOURCE.json")))
        return f"{s['ref']}@{s['commit'][:7]}"
    except Exception:
        return "unknown"


def recon_counts():
    """Per-table export file counts (informational: they include one task's seed, so they are not a pass condition)."""
    out = {}
    for t in load_schema():
        out[f"{t['table_schema']}.{t['table_name']}"] = len(per_table(os.path.join(UNI, "Data"), t))
    return out


def per_table(root, t):
    f = os.path.join(root, t["table_schema"], t["table_name"] + ".json")
    if not os.path.exists(f):
        return []
    return [json.loads(r["row_data"]) if isinstance(r, dict) and isinstance(r.get("row_data"), str) else r
            for r in json.load(open(f))]


def key(v):
    return json.dumps(v, sort_keys=True, ensure_ascii=False)


def verify(db, schema, files):
    """Row counts (DB = loaded = combined dump = recon) and two parities per table: to_jsonb(t) equals the loaded text
    form exactly, and equals the combined dump once nested JSON is parsed on both sides."""
    recon = recon_counts()
    dump = {}
    for r in json.load(open(os.path.join(UNI, "Data", "MoveOps_Base_Universe_Complete_Data.json"))):
        dump.setdefault(r["source"], []).append(key(json.loads(r["row_data"])))
    q = []
    for t in schema:
        full = f"{t['table_schema']}.{t['table_name']}"
        tq = f"{qi(t['table_schema'])}.{qi(t['table_name'])}"
        q.append(f"SELECT '{full}', (SELECT count(*) FROM {tq}), (SELECT count(*) FROM (SELECT row_data FROM public._load_stage "
                 f"WHERE source = '{full}' EXCEPT ALL SELECT to_jsonb(t) FROM {tq} t) x)")
    res = psql(db, " UNION ALL ".join(q) + " ORDER BY 1").stdout.split("\n")
    exported = {}
    for t in schema:
        full = f"{t['table_schema']}.{t['table_name']}"
        tq = f"{qi(t['table_schema'])}.{qi(t['table_name'])}"
        out = psql(db, f"SELECT to_jsonb(t)::text FROM {tq} t").stdout
        exported[full] = sorted(key(json.loads(l)) for l in out.split("\n") if l)
    bad, total = 0, 0
    lines = ["table\tdb\tloaded\tcombined_dump\tper_table_file\texact_mismatch\tdeep_mismatch_vs_dump\tverdict"]
    for line in filter(None, res):
        full, n, mis = line.split("|")
        n, mis = int(n), int(mis)
        f, c, r = files.get(full, 0), len(dump.get(full, [])), recon.get(full, 0)
        deep_mis = 0 if exported[full] == sorted(dump.get(full, [])) else max(1, len(set(exported[full]) ^ set(dump.get(full, []))))
        ok = n == f == c and mis == 0 and deep_mis == 0  # r (per-table files) is informational
        bad += not ok
        total += n
        if n or r or not ok:
            lines.append(f"{full}\t{n}\t{f}\t{c}\t{r}\t{mis}\t{deep_mis}\t{'OK' if ok else 'MISMATCH'}")
    lines.append(f"# TOTAL\t{total}\t{sum(files.values())}\t{sum(len(v) for v in dump.values())}\t{sum(recon.values())}\t\t\t"
                 f"{'PASS' if not bad else f'FAIL ({bad})'}")
    rep = os.path.join(DATA, f"{db}_rowcounts.tsv")
    open(rep, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"verify: {len(schema)} tables, {sum(1 for v in files.values() if v)} non-empty, {total} rows; "
          f"{'PASS' if not bad else 'FAIL'} -> {os.path.relpath(rep, PACK)}")
    if bad:
        raise SystemExit("verify FAILED")


# ---------------------------------------------------------------- changelog replay
def dq(text, tag="j"):
    t = f"${tag}$"
    while t in text:
        tag += "x"
        t = f"${tag}$"
    return f"{t}{text}{t}"


def changelog_sql(path_or_text):
    """4_Changelog.json (platform public._changelog export) -> SQL that replays it, each statement guarded to touch 1 row."""
    raw = open(path_or_text).read() if os.path.exists(path_or_text) else path_or_text
    rows = json.loads(raw) if raw.strip() else []
    pks = pk_map()
    recs = [json.loads(r["row_data"]) if isinstance(r["row_data"], str) else r["row_data"] for r in rows]
    recs.sort(key=lambda r: r["id"])
    out = [f"-- replay of a platform public._changelog export: {len(recs)} rows, in id order"]
    for r in recs:
        full = f"{r['schema_name']}.{r['table_name']}"
        tq = f"{qi(r['schema_name'])}.{qi(r['table_name'])}"
        cf, op = r.get("changed_fields") or {}, r["operation"]
        try:
            rid = json.loads(r["row_id"])
        except Exception:
            rid = r["row_id"]
        if not isinstance(rid, dict):
            rid = {pks[full][0]: rid}
        where = " AND ".join(f"x.{qi(k)}::text = {dq(str(v) if not isinstance(v, str) else v, 'k')}" for k, v in rid.items())
        if op == "INSERT":
            stmt = f"INSERT INTO {tq} SELECT * FROM jsonb_populate_record(NULL::{tq}, {dq(json.dumps(cf, ensure_ascii=False))}::jsonb)"
        elif op == "DELETE":
            stmt = f"DELETE FROM {tq} x WHERE {where}"
        elif op == "UPDATE" and not cf:  # the platform logs a touch with no changed fields: check the row exists
            stmt = f"PERFORM 1 FROM {tq} x WHERE {where}"
        elif op == "UPDATE":
            new = {k: v["new"] for k, v in cf.items()}
            cols = ", ".join(qi(k) for k in new)
            sel = ", ".join(f"r.{qi(k)}" for k in new)
            stmt = (f"UPDATE {tq} x SET ({cols}) = (SELECT {sel} FROM jsonb_populate_record(NULL::{tq}, "
                    f"{dq(json.dumps(new, ensure_ascii=False))}::jsonb) r) WHERE {where}")
        else:
            raise SystemExit(f"changelog row {r['id']}: unknown operation {op}")
        out.append(f"-- changelog {r['id']} {op} {full} {r['row_id']} ({r.get('timestamp', '')})")
        # MoveOps: a changelog can open with DELETEs of an earlier task's rows (the platform environment is reused and
        # cleaned between tasks; task ...f0b6 starts with 10 such deletes). On the clean base they touch 0 rows: allowed.
        bad = "n > 1" if op == "DELETE" else "n <> 1"
        out.append(f"DO $do$ DECLARE n int; BEGIN {stmt}; GET DIAGNOSTICS n = ROW_COUNT; "
                   f"IF {bad} THEN RAISE EXCEPTION 'changelog row {r['id']} touched % rows', n; END IF; END $do$;")
    return "\n".join(out) + "\n", recs


# ---------------------------------------------------------------- seeds
def sha8(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:8]


def seed_db(seed, force=False):
    if not db_exists(BASE_DB):
        raise SystemExit(f"no base {BASE_DB}: run without --seed first")
    db = f"{BASE_DB}_s{sha8(seed)}"
    guard(db)
    if db_exists(db):
        if not force:
            print(f"seed: {db} exists (sha256 {sha8(seed)} of {seed})")
            return db
        dropdb(db)
    before = counts(BASE_DB)
    createdb(db, BASE_DB)
    p = psql(db, file=seed, single=True, check=False)
    if p.returncode != 0:
        dropdb(db)
        raise SystemExit(f"seed {seed} failed on a copy of {BASE_DB} (dropped):\n{p.stderr.strip()[-3000:]}")
    after = counts(db)
    psql(db, f"COMMENT ON DATABASE {db} IS 'MoveOps base {BASE_DB} + seed {os.path.basename(seed)} sha256:{sha8(seed)}';")
    delta = {k: after[k] - before.get(k, 0) for k in after if after[k] != before.get(k, 0)}
    print(f"seed: {db} built from {seed}; row deltas: " + ", ".join(f"{k} {v:+d}" for k, v in sorted(delta.items())))
    return db


def counts(db):
    q = ("SELECT table_schema || '.' || table_name FROM information_schema.tables WHERE table_schema NOT IN "
         "('pg_catalog', 'information_schema') AND table_type = 'BASE TABLE' ORDER BY 1")
    names = psql(db, q).stdout.split()
    res = psql(db, " UNION ALL ".join(f"SELECT '{n}', count(*) FROM {n}" for n in names)).stdout.split("\n")
    return {a: int(b) for a, b in (l.split("|") for l in res if l)}


def inject_ids(sql):
    """Primary ids of rows the inject inserts (first quoted value of each VALUES tuple)."""
    return set(re.findall(r"(?:VALUES|\),)\s*\(\s*'([^']+)'", sql))


def assemble_task(task, ref=None):
    ref = ref or TASK_REFS.get(task, DEFAULT_REF)
    base = f"{TASKS_PATH}/{task}"
    cl = git_show(ref, f"{base}/4_Changelog.json") or ""
    inj = git_show(ref, f"{base}/9_Universe_inject.sql") or ""
    cl_sql, recs = changelog_sql(cl) if cl.strip() else ("", [])
    cl_ids = set()
    for r in recs:
        try:
            v = json.loads(r["row_id"])
            cl_ids.add(str(v.get("id", r["row_id"])) if isinstance(v, dict) else str(v))
        except Exception:
            cl_ids.add(str(r["row_id"]))
    ids = inject_ids(inj)
    if not inj.strip() and not recs:
        raise SystemExit(f"{task}: no inject SQL and no changelog on {ref}")
    if not recs:
        rule, parts = "inject only (no changelog)", [inj]
    elif not inj.strip():
        rule, parts = "changelog only (inject empty)", [cl_sql]
    elif cl_ids and all(f"'{i}'" in inj for i in cl_ids) and len(recs) == inj.upper().count("INSERT INTO") + inj.upper().count("DELETE FROM") + inj.upper().count("UPDATE "):
        # MoveOps: email.emails inserts list "folder" first, so the first-value id guess ('inbox') is not the key; the
        # same-seed test is instead "every changelog row id is a literal in the inject, and the statement counts agree"
        rule, parts = f"inject only (every one of the {len(recs)} changelog row ids is a literal in the inject: same seed)", [inj]
    elif ids and ids <= cl_ids:
        rule, parts = f"inject only (all {len(ids)} inject ids are in the {len(recs)}-row changelog: same seed)", [inj]
    elif ids and not ids & cl_ids:
        rule, parts = f"changelog ({len(recs)} rows) then inject ({len(ids)} new ids absent from the changelog: a later append)", [cl_sql, inj]
    else:
        raise SystemExit(f"{task}: inject and changelog overlap partly ({len(ids & cl_ids)} of {len(ids)} ids); decide by hand")
    d = os.path.join(SEEDS, task)
    os.makedirs(d, exist_ok=True)
    if cl.strip():
        open(os.path.join(d, "4_Changelog.json"), "w").write(cl)
    if inj.strip():
        open(os.path.join(d, "9_Universe_inject.sql"), "w").write(inj)
    sha = subprocess.run(["git", "-C", REPO, "rev-parse", ref], capture_output=True, text=True, check=True).stdout.strip()
    head = f"-- MoveOps seed for task {task}, assembled by packs/moveops/tools/load_universe.py from {ref}@{sha[:7]}\n-- rule: {rule}\n"
    seed = os.path.join(d, "seed.sql")
    open(seed, "w").write(head + "\n".join(p if p.endswith("\n") else p + "\n" for p in parts))
    print(f"task {task}: {rule} -> {os.path.relpath(seed, PACK)}")
    return seed, rule


def status():
    q = "SELECT datname FROM pg_database WHERE datname LIKE 'moveops\\_%' ORDER BY 1"
    for db in psql("postgres", q).stdout.split():
        c = counts(db)
        print(f"{db}\t{sum(v for k, v in c.items() if k != 'public._changelog')} rows\tchangelog {c.get('public._changelog', 0)}\t"
              + psql(db, f"SELECT shobj_description(oid, 'pg_database') FROM pg_database WHERE datname = '{db}'").stdout.strip())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ref", default=DEFAULT_REF)
    ap.add_argument("--force", action="store_true", help="re-export and rebuild (base) or rebuild (seeded copy)")
    ap.add_argument("--seed", help="seed SQL to apply on a copy of the base")
    ap.add_argument("--task", action="append", help="task folder name under Previous_Tasks/moveops (repeatable)")
    ap.add_argument("--changelog-sql", help="convert a 4_Changelog.json to replay SQL (with --out)")
    ap.add_argument("--out")
    ap.add_argument("--status", action="store_true")
    a = ap.parse_args()
    if a.status:
        return status()
    if a.changelog_sql:
        sql, recs = changelog_sql(a.changelog_sql)
        open(a.out, "w").write(sql) if a.out else sys.stdout.write(sql)
        return
    if (a.force and not (a.seed or a.task)) or not os.path.exists(os.path.join(UNI, "SOURCE.json")):
        export(a.ref)
    if not (a.seed or a.task):
        return build_base(BASE_DB, a.force)
    if not db_exists(BASE_DB):
        build_base(BASE_DB, False)
    if a.seed:
        seed_db(a.seed, a.force)
    for t in a.task or []:
        seed, _ = assemble_task(t)
        seed_db(seed, a.force)


if __name__ == "__main__":
    main()

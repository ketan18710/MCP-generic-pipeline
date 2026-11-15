#!/usr/bin/env python3
"""StarPM universe loader (stdlib only): git export -> PostgreSQL 16 base -> seeded task copies.

  python3 packs/starpm/tools/load_universe.py                    # export (if missing) + build + verify the base
  python3 packs/starpm/tools/load_universe.py --force            # re-export and rebuild the base
  python3 packs/starpm/tools/load_universe.py --seed <file.sql>  # base copy + seed -> starpm_2026_07_01_s<sha8>
  python3 packs/starpm/tools/load_universe.py --task <task>      # assemble the task's seed from git, then --seed it
  python3 packs/starpm/tools/load_universe.py --changelog-sql <4_Changelog.json> --out <file.sql>
  python3 packs/starpm/tools/load_universe.py --status

Source (read only): `git -C <repo> show <ref>:<path>`; the repo's working tree is never touched.
- Universe: <ref>:StarPM_Base_Universe/ (default ref v4-StarPM). Copied to packs/starpm/universe/data/StarPM_Base_Universe/
  with SOURCE.json (commit sha and blob shas).
- Which rows: the combined dump Data/StarPM_Base_Universe_Complete_Data.json (3,892 rows; identical at the base-sync
  commit 55a1986 and at v4-StarPM 8fdbb4e; equal to recon/starpm_table_rowcounts.tsv). The per-table files are NOT a
  clean base: at 55a1986 they hold task 6a62cca28baa8e61615012b4's 29 changelog rows, and at 8fdbb4e task
  6a6525cd79712508d8dafd97's seed (3 extra rows, 5 Airtable records and 3 HubSpot objects edited).
- Exact text form: the combined dump is deep-parsed (text columns such as slack members_json/files_json appear as
  lists), so each dump row takes its platform text form from a per-table row (8fdbb4e first, then 55a1986, exported to
  universe/data/text_donors/55a1986/) that is equal to it once nested JSON is parsed. A dump row with no such donor
  would be re-serialised with json.dumps and counted as a fallback (0 in the current export).

Database layout: the platform's own. One PostgreSQL schema per service (airtable, contacts, gcalendar, gmail, hubspot,
linear, quickbooks, slack, public), the platform's table and column names and types from 8_Universe_Schema.json, the
sequences the defaults name (including agent_env_internal._changelog_id_seq). So `to_jsonb(t)` re-creates the platform
export byte for byte (checked: PARITY per table), and inject SQL written for the platform runs verbatim.
Primary keys: universe.json pk_fields, except quickbooks.quickbooks_entities = (id, entity_type), which is what the
platform's own _changelog row_id carries ({"id": ..., "entity_type": ...}).
public._changelog is kept by row triggers installed after the base load (INSERT/DELETE: the full row;
UPDATE: {col: {old, new}} for the changed columns), so a seed or a simulator write leaves a platform-shaped changelog.

Rows are inserted with jsonb_populate_record(NULL::<table>, row_data), so every type is converted by PostgreSQL itself.
Row counts are checked against packs/starpm/recon/starpm_table_rowcounts.tsv, the per-table files and the combined dump.

Seeds. A seeded DB is `createdb -T <base>` plus the seed SQL in one transaction (ON_ERROR_STOP); its name is
<base>_s<sha8>, sha8 = sha256 of the seed file bytes (the HarmonyGames convention). --task assembles
universe/data/seeds/<task>/seed.sql from the task's 4_Changelog.json (replayed as SQL) and 9_Universe_inject.sql:
- inject only, when every row the inject inserts is already in the changelog (the changelog is the same seed) or there
  is no changelog;
- changelog then inject, when the inject's rows are absent from the changelog (an append made after the export);
- changelog only, when the inject is empty;
- partial overlap stops with an error (decide by hand).
Only databases named starpm_* are ever created or dropped.
"""
import argparse, hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
DATA = os.path.join(PACK, "universe", "data")
UNI = os.path.join(DATA, "StarPM_Base_Universe")
SEEDS = os.path.join(DATA, "seeds")
ROWCOUNTS = os.path.join(PACK, "recon", "starpm_table_rowcounts.tsv")
REPO = os.path.expanduser("~/Desktop/Personal/MCP_Eval_V3")
UNI_PATH = "StarPM_Base_Universe"
TASKS_PATH = "Previous_Tasks/starpm"
BASE_DB = "starpm_2026_07_01"
PG = {"host": os.path.expanduser("~/.hg_localdb/sock"), "port": "54316", "user": "postgres",
      "bin": "/opt/homebrew/opt/postgresql@16/bin"}
PK_OVERRIDE = {"quickbooks.quickbooks_entities": ["id", "entity_type"]}
TASK_REFS = {"6a6525cd79712508d8dafd97": "harmony-games-v4"}
DONOR_REF = "55a1986"  # base-sync commit; its per-table files supply the text form of the rows edited later
DONORS = os.path.join(DATA, "text_donors", DONOR_REF)  # the one StarPM task archived only on that branch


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
    donor = git_ls(DONOR_REF, f"{UNI_PATH}/Data")
    for blob, name in donor:
        if name.endswith("Complete_Data.json"):
            continue
        dst = os.path.join(DONORS, name[len(UNI_PATH) + 1:])
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "wb") as f:
            f.write(git_show(DONOR_REF, name, binary=True))
    src["text_donor_ref"] = DONOR_REF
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
    if not re.fullmatch(r"starpm_[a-z0-9_]+", db):
        raise SystemExit(f"refusing to touch database {db!r}: only starpm_* databases are managed here")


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


def load_schema():
    return json.load(open(os.path.join(UNI, "8_Universe_Schema.json")))


def pk_map():
    pk = json.load(open(os.path.join(UNI, "universe.json")))["pk_fields"]
    out = {k: ([v] if isinstance(v, str) else v) for k, v in pk.items()}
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
        if pks.get(full):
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
        if full == "public._changelog" or not pks.get(full):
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
    """{table: [row]}: the combined dump's rows, each in the platform's exact text form from a deep-equal donor row."""
    dump = {}
    for r in json.load(open(os.path.join(UNI, "Data", "StarPM_Base_Universe_Complete_Data.json"))):
        dump.setdefault(r["source"], []).append(r["row_data"])
    out, stats = {}, {"donor_head": 0, "donor_sync": 0, "fallback": 0}
    for t in schema:
        full = f"{t['table_schema']}.{t['table_name']}"
        texty = {c["column"] for c in t["columns"] if c["type"] in ("text", "character varying")}
        donors = {}
        for tag, root in (("donor_sync", os.path.join(DONORS, "Data")), ("donor_head", os.path.join(UNI, "Data"))):
            for r in per_table(root, t):
                donors[key(r)] = (tag, r)  # head overrides sync on equal content
        rows = []
        for d in dump.get(full, []):
            hit = donors.get(key(d))
            if hit:
                stats[hit[0]] += 1
                rows.append(hit[1])
            else:
                stats["fallback"] += 1
                rows.append({k: (json.dumps(v) if k in texty and isinstance(v, (list, dict)) else v) for k, v in d.items()})
        out[full] = rows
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
    print(f"rows: {sum(stats.values())} from the combined dump; text form from v4-StarPM per-table rows {stats['donor_head']}, "
          f"from {DONOR_REF} per-table rows {stats['donor_sync']}, re-serialised fallback {stats['fallback']}")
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
    psql(db, f"COMMENT ON DATABASE {db} IS 'StarPM base universe 2026-07-01 from {source_tag()}; built by packs/starpm/tools/load_universe.py';")
    print(f"base: {db} built; changelog triggers on {len(triggers(schema)) - 1} tables")


def source_tag():
    try:
        s = json.load(open(os.path.join(UNI, "SOURCE.json")))
        return f"{s['ref']}@{s['commit'][:7]}"
    except Exception:
        return "unknown"


def recon_counts():
    out = {}
    for line in open(ROWCOUNTS):
        if line.startswith(("#", "source")) or not line.strip():
            continue
        k, v = line.rstrip("\n").split("\t")
        out[k] = int(v)
    return out


def verify(db, schema, files):
    """Row counts (DB = loaded = combined dump = recon) and two parities per table: to_jsonb(t) equals the loaded text
    form exactly, and equals the combined dump once nested JSON is parsed on both sides."""
    recon = recon_counts()
    dump = {}
    for r in json.load(open(os.path.join(UNI, "Data", "StarPM_Base_Universe_Complete_Data.json"))):
        dump.setdefault(r["source"], []).append(key(r["row_data"]))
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
    lines = ["table\tdb\tloaded\tcombined_dump\trecon\texact_mismatch\tdeep_mismatch_vs_dump\tverdict"]
    for line in filter(None, res):
        full, n, mis = line.split("|")
        n, mis = int(n), int(mis)
        f, c, r = files.get(full, 0), len(dump.get(full, [])), recon.get(full, 0)
        deep_mis = 0 if exported[full] == sorted(dump.get(full, [])) else max(1, len(set(exported[full]) ^ set(dump.get(full, []))))
        ok = n == f == c == r and mis == 0 and deep_mis == 0
        bad += not ok
        total += n
        if n or not ok:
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
        out.append(f"DO $do$ DECLARE n int; BEGIN {stmt}; GET DIAGNOSTICS n = ROW_COUNT; "
                   f"IF n <> 1 THEN RAISE EXCEPTION 'changelog row {r['id']} touched % rows', n; END IF; END $do$;")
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
    psql(db, f"COMMENT ON DATABASE {db} IS 'StarPM base {BASE_DB} + seed {os.path.basename(seed)} sha256:{sha8(seed)}';")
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
    ref = ref or TASK_REFS.get(task, "v4-StarPM")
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
    head = f"-- StarPM seed for task {task}, assembled by packs/starpm/tools/load_universe.py from {ref}@{sha[:7]}\n-- rule: {rule}\n"
    seed = os.path.join(d, "seed.sql")
    open(seed, "w").write(head + "\n".join(p if p.endswith("\n") else p + "\n" for p in parts))
    print(f"task {task}: {rule} -> {os.path.relpath(seed, PACK)}")
    return seed, rule


def status():
    q = "SELECT datname FROM pg_database WHERE datname LIKE 'starpm\\_%' ORDER BY 1"
    for db in psql("postgres", q).stdout.split():
        c = counts(db)
        print(f"{db}\t{sum(v for k, v in c.items() if k != 'public._changelog')} rows\tchangelog {c.get('public._changelog', 0)}\t"
              + psql(db, f"SELECT shobj_description(oid, 'pg_database') FROM pg_database WHERE datname = '{db}'").stdout.strip())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ref", default="v4-StarPM")
    ap.add_argument("--force", action="store_true", help="re-export and rebuild (base) or rebuild (seeded copy)")
    ap.add_argument("--seed", help="seed SQL to apply on a copy of the base")
    ap.add_argument("--task", action="append", help="task folder name under Previous_Tasks/starpm (repeatable)")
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

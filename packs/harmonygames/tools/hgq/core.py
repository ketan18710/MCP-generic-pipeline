"""hgq: compose one read-only "superquery" from probe templates, and ingest its pasted JSON result.

    python3 hgq.py probes [--grep TEXT]            list probe templates
    python3 hgq.py build  PLAN.json [--exclude A,B] write PLAN.sql + PLAN.blocks.json
    python3 hgq.py ingest RESULT.json [--out DIR] [--map ALIAS=probe]
                                                    write DIR/<alias>.json + DIR/digest.md, update schema cache

The platform's Query tab shows one result per run as copyable JSON, so every round is a single
SELECT whose rows are (id, purpose, query, result-as-JSON). Standard library only; Python 3.9.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import re
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
PROBES_FILE = HERE / "probes.sql"
CACHE_FILE = ROOT / "knowledge" / "schema_cache.json"

KNOWN_SCHEMAS = ("slack", "gmail", "gdrive", "gdocs", "gsheets", "gslides", "gcal", "contacts",
                 "linear", "trello", "confluence", "github", "snowflake", "public")
MODES = ("rows", "row", "value")
COSTS = {"light": 1, "medium": 3, "heavy": 6}
DEFAULT_BUDGET = 10
PARAM_KINDS = ("str", "int", "ident", "list")
ALIAS_RE = re.compile(r"^[A-Za-z0-9_]{1,40}$")
IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)?$")
PLACEHOLDER_RE = re.compile(r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")
# V3 freezes a task's universe at one of two dates, 00:00 UTC. A probe default "@universe" is that date and
# "@universe-105d" is 105 days before it; a plan names its date as "universe_date".
UNIVERSE_DATES = ("2025-10-01", "2026-02-14")
DEFAULT_UNIVERSE = "2026-02-14"
UNIVERSE_DEFAULT_RE = re.compile(r"^@universe(?:-(\d+)d)?$")
FORBIDDEN_RE = re.compile(
    r"\b(insert|update|delete|merge|drop|alter|create|truncate|grant|revoke|copy|vacuum|call|do|set|reset|"
    r"lock|comment|refresh|reindex|cluster|listen|notify|prepare|execute|begin|commit|rollback)\b",
    re.IGNORECASE)
REF_RE = re.compile(r"\b(" + "|".join(KNOWN_SCHEMAS) + r")\.([A-Za-z_][A-Za-z0-9_]*)\b")
CACHE_PROBES = {"schema_tables": "tables", "schema_columns": "columns", "columns_like": "columns"}


class HgqError(Exception):
    pass


# --------------------------------------------------------------------------- probe library

class Param:
    def __init__(self, name: str, kind: str = "str", default: str | None = None):
        if kind not in PARAM_KINDS:
            raise HgqError(f"unknown param type {kind!r} for {name!r}")
        self.name, self.kind, self.default = name, kind, default


def check_cost(cost: str, label: str) -> str:
    if cost not in COSTS:
        raise HgqError(f"{label}: cost must be one of {sorted(COSTS)}, got {cost!r}")
    return cost


class Probe:
    def __init__(self, pid: str, purpose: str, mode: str, params: list[Param], sql: str, cost: str = "heavy"):
        self.id, self.purpose, self.mode, self.params, self.sql = pid, purpose, mode, params, sql
        self.cost = check_cost(cost, f"probe {pid}")


class Block:
    def __init__(self, alias: str, purpose: str, mode: str, sql: str,
                 probe: str | None = None, params: dict | None = None, cost: str = "heavy"):
        self.alias, self.purpose, self.mode, self.sql = alias, purpose, mode, sql
        self.probe, self.params = probe, params or {}
        self.cost = check_cost(cost, alias)


def clean_sql(sql: str) -> str:
    """Drop full-line comments and trailing semicolons."""
    lines = [line for line in sql.splitlines() if not line.strip().startswith("--")]
    out = "\n".join(lines).strip()
    while out.endswith(";"):
        out = out[:-1].rstrip()
    return out


def parse_param_spec(spec: str) -> list[Param]:
    params = []
    for part in (p.strip() for p in spec.split(";")):
        if not part:
            continue
        default = None
        if "=" in part:
            part, default = part.split("=", 1)
            default = default.strip()
        name, _, kind = part.partition(":")
        params.append(Param(name.strip(), kind.strip() or "str", default))
    return params


def load_probes(path: Path = PROBES_FILE) -> dict[str, Probe]:
    probes: dict[str, Probe] = {}
    current: dict | None = None
    in_header = False

    def finish(entry: dict | None) -> None:
        if entry is None:
            return
        pid = entry["id"]
        sql = clean_sql("\n".join(entry["lines"]))
        if not sql:
            raise HgqError(f"probe {pid}: no SQL")
        mode = entry.get("mode", "rows")
        if mode not in MODES:
            raise HgqError(f"probe {pid}: mode must be one of {MODES}")
        params = parse_param_spec(entry.get("params", ""))
        undeclared = set(PLACEHOLDER_RE.findall(sql)) - {p.name for p in params}
        if undeclared:
            raise HgqError(f"probe {pid}: undeclared placeholders {sorted(undeclared)}")
        if pid in probes:
            raise HgqError(f"probe {pid}: defined twice")
        check_readonly(sql, f"probe {pid}")
        probes[pid] = Probe(pid, entry.get("purpose", pid), mode, params, sql, entry.get("cost", "heavy"))

    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.rstrip()
        marker = re.match(r"^--\s*@probe\s+([A-Za-z0-9_]+)\s*$", line)
        if marker:
            finish(current)
            current, in_header = {"id": marker.group(1), "lines": []}, True
            continue
        if current is None:
            continue
        if in_header:
            header = re.match(r"^--\s*(purpose|mode|params|cost)\s*:\s*(.*)$", line)
            if header:
                current[header.group(1)] = header.group(2).strip()
                continue
            in_header = False
        current["lines"].append(line)
    finish(current)
    return probes


# --------------------------------------------------------------------------- rendering and checks

def sql_literal(value: Any) -> str:
    return "'" + str(value).replace("'", "''") + "'"


def render_param(param: Param, value: Any) -> str:
    if param.kind == "str":
        if isinstance(value, (list, dict)):
            raise HgqError(f"param {param.name!r} expects a single value, got {type(value).__name__}")
        return sql_literal(value)
    if param.kind == "int":
        try:
            return str(int(str(value)))
        except ValueError:
            raise HgqError(f"param {param.name!r} must be an integer, got {value!r}") from None
    if param.kind == "ident":
        if not IDENT_RE.match(str(value)):
            raise HgqError(f"param {param.name!r} must be an identifier like schema.table, got {value!r}")
        return str(value)
    items = value if isinstance(value, list) else [v for v in str(value).split("|") if v != ""]
    if not items:
        raise HgqError(f"param {param.name!r} must be a non-empty list")
    return "(" + ", ".join(sql_literal(v) for v in items) + ")"


def check_universe(date: str) -> str:
    if date not in UNIVERSE_DATES:
        raise HgqError(f"universe_date must be one of {list(UNIVERSE_DATES)} (V3), got {date!r}")
    return date


def resolve_default(default: str, universe: str) -> str:
    m = UNIVERSE_DEFAULT_RE.match(default)
    if not m:
        return default
    return (_dt.date.fromisoformat(universe) - _dt.timedelta(days=int(m.group(1) or 0))).isoformat()


def render_probe(probe: Probe, given: dict, universe: str = DEFAULT_UNIVERSE) -> str:
    known = {p.name for p in probe.params}
    unknown = set(given) - known
    if unknown:
        raise HgqError(f"probe {probe.id}: unknown params {sorted(unknown)} (declared: {sorted(known)})")
    values = {}
    for p in probe.params:
        if p.name in given:
            values[p.name] = render_param(p, given[p.name])
        elif p.default is not None:
            values[p.name] = render_param(p, resolve_default(p.default, universe))
        else:
            raise HgqError(f"probe {probe.id}: missing param {p.name!r}")
    return PLACEHOLDER_RE.sub(lambda m: values[m.group(1)], probe.sql)


def strip_literals(sql: str) -> str:
    sql = re.sub(r"\$(\w*)\$.*?\$\1\$", " ", sql, flags=re.S)
    return re.sub(r"'(?:[^']|'')*'", " ", sql)


def check_readonly(sql: str, label: str) -> None:
    bare = re.sub(r'"(?:[^"]|"")*"', " ", strip_literals(sql))
    if not re.match(r"^\s*(select|with)\b", bare, re.IGNORECASE):
        raise HgqError(f"{label}: a block must start with SELECT or WITH")
    hit = FORBIDDEN_RE.search(bare)
    if hit:
        raise HgqError(f"{label}: keyword {hit.group(1)!r} is not allowed (read-only SELECTs only)")
    if ";" in bare:
        raise HgqError(f"{label}: ';' is not allowed inside a block")


def load_cache(path: Path | None = None) -> dict:
    path = path or CACHE_FILE
    if not Path(path).exists():
        return {}
    return json.loads(Path(path).read_text(encoding="utf-8"))


def schema_warnings(sql: str, cache: dict, label: str) -> list[str]:
    tables = (cache or {}).get("tables") or {}
    if not tables:
        return []
    warns = set()
    for schema, table in REF_RE.findall(strip_literals(sql)):
        if table not in tables.get(schema, []):
            warns.add(f"{label}: {schema}.{table} is not in the schema cache")
    return sorted(warns)


# --------------------------------------------------------------------------- composing

def wrap(mode: str, sql: str) -> str:
    if mode == "rows":
        return "(SELECT coalesce(jsonb_agg(to_jsonb(x)), '[]'::jsonb) FROM (\n" + sql + "\n    ) x)"
    if mode == "row":
        return "(SELECT to_jsonb(x) FROM (\n" + sql + "\n    ) x LIMIT 1)"
    return "(\n" + sql + "\n    )"


def dollar_tag(sql: str) -> str:
    for i in range(100):
        tag = "q" if i == 0 else f"q{i}"
        if f"${tag}$" not in sql:
            return tag
    raise HgqError("no free dollar-quote tag")


def compose(blocks: list[Block], title: str = "", source: str = "", result_name: str = "") -> str:
    if not blocks:
        raise HgqError("nothing to compose: no blocks")
    stamp = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    head = [
        f"-- hgq superquery: {title}",
        f"-- generated {stamp} from {source}; {len(blocks)} blocks; read-only.",
        "-- Paste into Database > Query > Run Query. Save the JSON output"
        + (f" as {result_name}" if result_name else "") + ".",
        "-- If one block errors, rebuild without it: python3 hgq.py build <plan> --exclude ALIAS",
        "",
    ]
    parts = []
    for i, b in enumerate(blocks, 1):
        tag = dollar_tag(b.sql)
        parts.append(
            f"  -- [{b.alias}] {b.purpose.splitlines()[0] if b.purpose else ''}\n"
            f"  SELECT {i} AS ord, {sql_literal(b.alias)}::text AS id, {sql_literal(b.purpose)}::text AS purpose,\n"
            f"    ${tag}${b.sql}${tag}$::text AS query,\n"
            f"    {wrap(b.mode, b.sql)}::jsonb AS result")
    body = "\n\n  UNION ALL\n".join(parts)
    return "\n".join(head) + "SELECT id, purpose, query, result\nFROM (\n" + body + "\n) blocks\nORDER BY ord;\n"


def pack(blocks: list[Block], budget: int = DEFAULT_BUDGET) -> list[list[Block]]:
    """Group blocks into load-safe parts: heavy blocks run alone; light/medium fill a part up to the budget."""
    parts: list[list[Block]] = []
    current: list[Block] = []
    used = 0
    for block in blocks:
        if block.cost == "heavy":
            continue
        weight = COSTS[block.cost]
        if current and used + weight > budget:
            parts.append(current)
            current, used = [], 0
        current.append(block)
        used += weight
    if current:
        parts.append(current)
    parts.extend([block] for block in blocks if block.cost == "heavy")
    return parts


def load_plan(path: Path, probes: dict[str, Probe], exclude: list[str] | None = None) -> tuple[dict, list[Block]]:
    plan = json.loads(Path(path).read_text(encoding="utf-8"))
    defaults = plan.get("defaults", {})
    universe = check_universe(plan.get("universe_date", DEFAULT_UNIVERSE))
    exclude = list(exclude or [])
    blocks: list[Block] = []
    seen: set[str] = set()
    for spec in plan.get("blocks", []):
        alias = spec.get("as") or spec.get("probe")
        if not alias or not ALIAS_RE.match(alias):
            raise HgqError(f"bad block alias {alias!r} (letters, digits, underscore; max 40)")
        if alias in seen:
            raise HgqError(f"duplicate block alias {alias!r}")
        seen.add(alias)
        if alias in exclude:
            continue
        if "sql" in spec:
            sql = clean_sql(spec["sql"])
            if PLACEHOLDER_RE.search(sql):
                raise HgqError(f"{alias}: custom sql cannot use {{{{placeholders}}}}; write literal values")
            mode = spec.get("mode", "rows")
            if mode not in MODES:
                raise HgqError(f"{alias}: mode must be one of {MODES}")
            block = Block(alias, spec.get("purpose", alias), mode, sql, cost=spec.get("cost", "heavy"))
        else:
            pid = spec.get("probe")
            if pid not in probes:
                raise HgqError(f"{alias}: unknown probe {pid!r}")
            probe = probes[pid]
            declared = {p.name for p in probe.params}
            params = {k: v for k, v in defaults.items() if k in declared}
            params.update(spec.get("params", {}))
            block = Block(alias, spec.get("purpose", probe.purpose), probe.mode,
                          render_probe(probe, params, universe), pid, params, spec.get("cost", probe.cost))
        check_readonly(block.sql, alias)
        blocks.append(block)
    missing = sorted(set(exclude) - seen)
    if missing:
        raise HgqError(f"--exclude names unknown aliases: {missing}")
    return plan, blocks


def base_name(path: Path, suffixes: tuple[str, ...]) -> Path:
    name = path.name
    for suffix in suffixes:
        if name.endswith(suffix):
            return path.with_name(name[: -len(suffix)])
    return path.with_name(path.stem)


# --------------------------------------------------------------------------- ingesting

def parse_result_text(text: str) -> list[dict]:
    text = text.lstrip("﻿")
    starts = [i for i in (text.find("["), text.find("{")) if i >= 0]
    if not starts:
        raise HgqError("no JSON found in the result file")
    data, _ = json.JSONDecoder().raw_decode(text, min(starts))
    if isinstance(data, dict):
        data = data.get("rows") or data.get("data") or [data]
    if not isinstance(data, list):
        raise HgqError("result JSON must be a list of rows")
    items = []
    for row in data:
        if not isinstance(row, dict) or "id" not in row:
            raise HgqError("every result row needs an 'id' field")
        result = row.get("result")
        if isinstance(result, str):
            try:
                result = json.loads(result)
            except json.JSONDecodeError:
                pass
        items.append({"id": str(row["id"]), "purpose": row.get("purpose", ""),
                      "query": row.get("query", ""), "result": result})
    return items


def compact(value: Any, width: int) -> str:
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    text = text.replace("\n", " ")
    return text if len(text) <= width else text[:width] + "…"


def summarize(value: Any, max_items: int = 10, width: int = 400) -> list[str]:
    if isinstance(value, list):
        lines = [f"list, {len(value)} item(s)"]
        lines += ["- " + compact(item, width) for item in value[:max_items]]
        if len(value) > max_items:
            lines.append(f"- … {len(value) - max_items} more (see the block file)")
        return lines
    if isinstance(value, dict):
        keys = list(value)
        lines = [f"object, {len(keys)} key(s)"]
        lines += [f"- **{k}**: " + compact(value[k], width) for k in keys[: max_items * 3]]
        if len(keys) > max_items * 3:
            lines.append(f"- … {len(keys) - max_items * 3} more keys (see the block file)")
        return lines
    return ["value: " + compact(value, width)]


def update_cache(items: list[dict], probe_of: dict[str, str], path: Path | None = None) -> list[str]:
    path = Path(path or CACHE_FILE)
    cache = load_cache(path) or {}
    cache.setdefault("tables", {})
    cache.setdefault("columns", {})
    changed = []
    for item in items:
        kind = CACHE_PROBES.get(probe_of.get(item["id"], ""))
        if not kind or not isinstance(item["result"], dict):
            continue
        if kind == "tables":
            cache["tables"] = item["result"]
        else:
            cache["columns"].update(item["result"])
        changed.append(item["id"])
    if changed:
        cache["updated_at"] = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(cache, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return changed


def ingest(result_path: Path, out_dir: Path | None = None, extra_map: dict[str, str] | None = None,
           cache_path: Path | None = None) -> dict:
    result_path = Path(result_path)
    base = base_name(result_path, (".result.json", ".json"))
    out_dir = Path(out_dir) if out_dir else base
    items = parse_result_text(result_path.read_text(encoding="utf-8"))
    probe_of: dict[str, str] = {}
    sidecar = base.with_name(base.name + ".blocks.json")
    if sidecar.exists():
        probe_of.update({k: v.get("probe") or "" for k, v in json.loads(sidecar.read_text()).items()})
    probe_of.update(extra_map or {})
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    digest = [f"# Digest: {result_path.name}", "", f"Ingested {stamp}. {len(items)} block(s). "
              f"Full results: `{out_dir}/<id>.json`.", ""]
    for item in items:
        (out_dir / f"{item['id']}.json").write_text(
            json.dumps(item, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        probe = probe_of.get(item["id"])
        digest.append(f"## {item['id']}: {item['purpose']}" + (f"  _(probe `{probe}`)_" if probe else ""))
        digest += summarize(item["result"])
        digest.append("")
    (out_dir / "digest.md").write_text("\n".join(digest), encoding="utf-8")
    cached = update_cache(items, probe_of, cache_path)
    return {"out_dir": str(out_dir), "blocks": [i["id"] for i in items], "cache_updated_from": cached}


# --------------------------------------------------------------------------- CLI

def cmd_probes(args: argparse.Namespace) -> int:
    probes = load_probes()
    for pid in sorted(probes):
        p = probes[pid]
        text = f"{pid} {p.purpose}"
        if args.grep and args.grep.lower() not in text.lower():
            continue
        params = "; ".join(f"{x.name}:{x.kind}" + (f"={x.default}" if x.default is not None else "")
                           for x in p.params) or "-"
        print(f"{pid:<26} [{p.mode:<5}|{p.cost:<6}] {p.purpose}\n{'':<26} params: {params}")
    return 0


def cmd_build(args: argparse.Namespace) -> int:
    plan_path = Path(args.plan)
    exclude = [x.strip() for x in (args.exclude or "").split(",") if x.strip()]
    plan, blocks = load_plan(plan_path, load_probes(), exclude)
    base = base_name(plan_path, (".plan.json", ".json"))
    parts = [blocks] if args.single else pack(blocks, args.budget)
    title = plan.get("name", base.name)
    if "universe_date" in plan:
        print(f"universe date {plan['universe_date']}: probe windows end there")
    else:
        print(f"note: the plan sets no \"universe_date\"; {DEFAULT_UNIVERSE} assumed (V3 also uses 2025-10-01)")
    for n, group in enumerate(parts, 1):
        part_base = base if len(parts) == 1 else base.with_name(f"{base.name}.p{n}")
        label = title if len(parts) == 1 else f"{title} (part {n} of {len(parts)})"
        sql = compose(group, label, str(plan_path), part_base.name + ".result.json")
        part_base.with_name(part_base.name + ".sql").write_text(sql, encoding="utf-8")
        part_base.with_name(part_base.name + ".blocks.json").write_text(json.dumps(
            {b.alias: {"probe": b.probe, "params": b.params, "mode": b.mode, "cost": b.cost, "purpose": b.purpose}
             for b in group}, indent=2) + "\n", encoding="utf-8")
        load = sum(COSTS[b.cost] for b in group)
        print(f"wrote {part_base.name}.sql  load {load:>2}  blocks: {', '.join(f'{b.alias}({b.cost})' for b in group)}")
    if len(parts) > 1:
        print(f"{len(parts)} parts: paste and run them one at a time; save each output as <part>.result.json")
    cache = load_cache()
    if not cache:
        print("note: no schema cache yet; ingest a schema_tables result to enable table checks")
    for warning in (w for b in blocks for w in schema_warnings(b.sql, cache, b.alias)):
        print("WARN", warning)
    return 0


def cmd_ingest(args: argparse.Namespace) -> int:
    extra = {}
    for pair in args.map or []:
        alias, _, probe = pair.partition("=")
        if not alias or not probe:
            raise HgqError(f"--map expects ALIAS=probe, got {pair!r}")
        extra[alias] = probe
    if args.out and len(args.result) > 1:
        raise HgqError("--out works with a single result file")
    for result in args.result:
        info = ingest(Path(result), Path(args.out) if args.out else None, extra)
        print(f"ingested {len(info['blocks'])} block(s) into {info['out_dir']} (digest.md)")
        if info["cache_updated_from"]:
            print(f"schema cache updated from: {', '.join(info['cache_updated_from'])}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="hgq", description="Read-only superquery builder for the HarmonyGames Explorer")
    sub = parser.add_subparsers(dest="cmd")
    p = sub.add_parser("probes", help="list probe templates")
    p.add_argument("--grep")
    p.set_defaults(func=cmd_probes)
    p = sub.add_parser("build", help="compose PLAN.json into load-safe SQL part(s)")
    p.add_argument("plan")
    p.add_argument("--exclude", help="comma-separated block aliases to leave out")
    p.add_argument("--budget", type=int, default=DEFAULT_BUDGET,
                   help="load budget per part: light=1, medium=3; heavy blocks always run alone")
    p.add_argument("--single", action="store_true", help="force one file, ignoring load packing")
    p.set_defaults(func=cmd_build)
    p = sub.add_parser("ingest", help="split pasted JSON result file(s) into block files and a digest")
    p.add_argument("result", nargs="+")
    p.add_argument("--out")
    p.add_argument("--map", action="append", help="ALIAS=probe for results built without a sidecar")
    p.set_defaults(func=cmd_ingest)
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    try:
        return args.func(args)
    except HgqError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

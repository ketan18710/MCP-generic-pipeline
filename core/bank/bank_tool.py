#!/usr/bin/env python3
"""bank_tool.py: the failure-mechanism bank's checker, renderer and ledger (stdlib, Python 3.9+).

Commands
  validate                      schema check of bank.json (exit 1 on any ERROR)
  render                        regenerate BANK.md from bank.json
  add-evidence --id X --model M --project P --universe U --harness H --missed a --measured b --source path
               [--platform --date --setting --task --unit --quote --note --rate --status --basis --render]
                                append one measurement; upsert the (model, project) status
  set-status --id X --model M --project P --status S --basis "..." [--universe U --verdict V]
                                set or retire an entry in one context (retire = --status dead)
  status --model M --project P [--family F] [--tier T] [--show untested|all]
                                which entries are proven / partial / wall / caught / dead / untested in a context
  retest-due --model M [--project P]
                                entries never measured on that model (priors from other models listed first)
  --self-test                   run the built-in tests on a temporary bank

Options: --bank PATH (default: bank.json beside this file), --out PATH (render target, default BANK.md beside it).
"""
import argparse
import collections
import datetime
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_BANK = os.path.join(HERE, "bank.json")
DEFAULT_OUT = os.path.join(HERE, "BANK.md")

STATUSES = ["proven", "partial", "wall", "caught", "dead", "untested"]
TIERS = ["core", "paper-pool", "benchmark-pool"]
PORTABILITY = ["universal", "conditional", "project-specific"]
HARNESSES = ["platform-batch", "platform-verifier-local-grade", "replay", "habit-count", "local-sim", "cursor-sim",
             "blind-test", "benchmark-mining", "paper", "guide"]
KINDS = ["measured", "habit-count", "benchmark-mined", "literature", "guide", "platform-review"]
MEASURED_KINDS = ("measured", "habit-count", "platform-review")
REQUIRED = ["id", "name", "aliases", "family", "mechanism", "fairness_conditions", "placement", "how_to_measure",
            "evidence", "status_by_context", "portability", "last_measured", "retest_due", "sources", "tier"]
EV_REQUIRED = ["model", "harness", "project", "universe", "source"]  # runs_missed, runs_measured, rate, date: optional when the source gives none
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}(/\d{4}-\d{2}-\d{2})?$")


# ----------------------------------------------------------------- io
def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(bank, path):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(bank, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.replace(tmp, path)


def by_id(bank):
    return {e["id"]: e for e in bank["entries"]}


# ----------------------------------------------------------------- derived fields
def band(rate):
    if rate is None:
        return "untested"
    if rate >= 0.85:
        return "wall"
    if rate > 0.21:
        return "partial"
    return "caught"


def compute_last_measured(entry):
    best = None
    for e in entry.get("evidence", []):
        if e.get("kind") not in ("measured", "habit-count", "benchmark-mined"):
            continue
        d = e.get("date")
        key = (d or "").split("/")[-1]
        if best is None or key > best[0]:
            best = (key, e.get("model"), d)
    return None if best is None else {"model": best[1], "date": best[2]}


def models_measured(entry):
    return {e.get("model") for e in entry.get("evidence", []) if e.get("kind") in MEASURED_KINDS and e.get("valid", True)}


def status_in(entry, model, project):
    for s in entry.get("status_by_context", []):
        if s.get("model") == model and s.get("project") == project:
            return s
    return None


# ----------------------------------------------------------------- validate
def validate(bank):
    errs, warns = [], []
    for k in ("schema_version", "entries", "families", "statuses"):
        if k not in bank:
            errs.append("bank: missing top-level key %r" % k)
    families = set(bank.get("families", {}))
    ids = collections.Counter(e.get("id") for e in bank.get("entries", []))
    for i, n in ids.items():
        if n > 1:
            errs.append("duplicate id %r" % i)
    known = set(ids)
    aliases = collections.defaultdict(list)
    for e in bank.get("entries", []):
        eid = e.get("id", "<no id>")
        for k in REQUIRED:
            if k not in e:
                errs.append("%s: missing field %r" % (eid, k))
        if not ID_RE.match(str(eid)):
            errs.append("%s: id must be lower-case kebab" % eid)
        if e.get("family") not in families:
            errs.append("%s: family %r not in bank.families" % (eid, e.get("family")))
        for f in e.get("secondary_families") or []:
            if f not in families:
                errs.append("%s: secondary family %r unknown" % (eid, f))
        if e.get("tier") not in TIERS:
            errs.append("%s: tier %r not in %s" % (eid, e.get("tier"), TIERS))
        if not isinstance(e.get("mechanism"), str) or not e.get("mechanism", "").strip():
            errs.append("%s: mechanism must be a non-empty sentence" % eid)
        if not isinstance(e.get("fairness_conditions"), list) or not e.get("fairness_conditions"):
            errs.append("%s: fairness_conditions must be a non-empty list (use 'not recorded in source')" % eid)
        htm = e.get("how_to_measure") or {}
        for k in ("pre_seed", "rollout_probe"):
            if not htm.get(k):
                errs.append("%s: how_to_measure.%s missing" % (eid, k))
        port = e.get("portability") or {}
        if port.get("class") not in PORTABILITY:
            errs.append("%s: portability.class %r not in %s" % (eid, port.get("class"), PORTABILITY))
        if not e.get("sources"):
            errs.append("%s: sources empty" % eid)
        for a in e.get("aliases") or []:
            aliases[a].append(eid)
        for r in e.get("related") or []:
            if r not in known:
                errs.append("%s: related id %r does not exist" % (eid, r))
        if e.get("parent") and e["parent"] not in known:
            errs.append("%s: parent %r does not exist" % (eid, e["parent"]))
        for j, ev in enumerate(e.get("evidence") or []):
            tag = "%s evidence[%d]" % (eid, j)
            for k in EV_REQUIRED:
                if not ev.get(k):
                    errs.append("%s: %r must be set" % (tag, k))
            if ev.get("harness") not in HARNESSES:
                errs.append("%s: harness %r not in %s" % (tag, ev.get("harness"), HARNESSES))
            if ev.get("kind") not in KINDS:
                errs.append("%s: kind %r not in %s" % (tag, ev.get("kind"), KINDS))
            m, n, r = ev.get("runs_missed"), ev.get("runs_measured"), ev.get("rate")
            if m is not None and n is not None and m > n:
                errs.append("%s: runs_missed %s > runs_measured %s" % (tag, m, n))
            if r is not None and not (0 <= r <= 1):
                errs.append("%s: rate %s outside [0, 1]" % (tag, r))
            if m is not None and n and r is not None and abs(r - m / n) > 0.002:
                warns.append("%s: rate %s differs from %s/%s (kept as the source states it)" % (tag, r, m, n))
            if ev.get("date") and not DATE_RE.match(ev["date"]):
                errs.append("%s: date %r is not ISO (YYYY-MM-DD or YYYY-MM-DD/YYYY-MM-DD)" % (tag, ev["date"]))
            if ev.get("date") is None and not ev.get("date_basis"):
                warns.append("%s: no date and no date_basis" % tag)
            if not ev.get("quote"):
                warns.append("%s: no quote (copy the source's words)" % tag)
        for s in e.get("status_by_context") or []:
            if s.get("status") not in STATUSES:
                errs.append("%s: status %r not in %s" % (eid, s.get("status"), STATUSES))
            if not s.get("model") or not s.get("project"):
                errs.append("%s: status context needs model and project" % eid)
            if not s.get("basis"):
                errs.append("%s: status context %s/%s has no basis" % (eid, s.get("model"), s.get("project")))
            if s.get("status") in ("proven", "partial", "wall", "caught") and e.get("family") != "design-rule":
                has = any(ev.get("model") == s.get("model") and ev.get("project") == s.get("project") for ev in e.get("evidence", []))
                if not has:
                    errs.append("%s: status %r for %s/%s has no evidence row in that context" % (eid, s["status"], s.get("model"), s.get("project")))
        lm = compute_last_measured(e)
        if lm != e.get("last_measured"):
            errs.append("%s: last_measured %r should be %r (run add-evidence or fix by hand)" % (eid, e.get("last_measured"), lm))
        if e.get("paper_only") is not None:
            po = not any(ev.get("kind") in MEASURED_KINDS for ev in e.get("evidence", []))
            if po != e["paper_only"]:
                errs.append("%s: paper_only should be %s" % (eid, po))
    for a, owners in aliases.items():
        if len(owners) > 1:
            warns.append("alias %r on several entries: %s" % (a, ", ".join(owners)))
    return errs, warns


# ----------------------------------------------------------------- render
def esc(s):
    return str(s if s is not None else "").replace("|", "\\|").replace("\n", " ")


def short(s, n=170):
    s = esc(s)
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def fmt_n(ev):
    m, n = ev.get("runs_missed"), ev.get("runs_measured")
    unit = ev.get("unit", "runs")
    if m is None and n is None:
        return "—"
    mm = "?" if m is None else (("%g" % m) if isinstance(m, (int, float)) else str(m))
    nn = "?" if n is None else str(n)
    return "%s/%s%s" % (mm, nn, "" if unit == "runs" else " " + unit)


def fmt_rate(ev):
    if ev.get("rate") is not None:
        return "%.2f" % ev["rate"]
    if ev.get("rate_range"):
        a, b = ev["rate_range"]
        return "%.2f–%.2f" % (a, b)
    return "—"


def render(bank):
    E = bank["entries"]
    L = []
    w = L.append
    w("# Failure-mechanism bank")
    w("")
    w("Generated by `python3 core/bank/bank_tool.py render` from `core/bank/bank.json` (schema %s, updated %s). Do not edit "
      "this file by hand; edit `bank.json` or use `add-evidence` / `set-status`, then render. The schema is `core/bank/SCHEMA.md`." % (bank.get("schema_version"), bank.get("updated")))
    w("")
    w("Every number below is copied from the cited source. A status is always for one context: one model in one project. "
      "An entry with no status row for your (model, project) is **untested** there, whatever it did elsewhere.")
    w("")
    w("## How a new project uses the bank")
    w("")
    w("1. **Start from priors, not prices.** Run `bank_tool.py retest-due --model <your model>` and `status --model <your model> --project <your project>`. "
      "Everything is untested in a new context. Rank candidates by their status in the nearest measured context (same model first, then same family on another model), "
      "their portability class and their fairness conditions. A `universal` entry is a strong prior; `conditional` names the condition your universe must meet; "
      "`project-specific` depends on one platform's tools and usually needs re-deriving.")
    w("2. **Re-validate cheaply before seeding.** Use each entry's `how_to_measure.pre_seed` first (replay saved runs, count the stratum's open rate, "
      "count supply); then its `rollout_probe` on a calibrated local carrier: a hidden arm plus an in-run plain-view control, 4 runs, kills written before results "
      "(DEAD if caught in 3 or more of 4 with the control passed; PROBE FLAW if the control fails in 2 or more of 4; PROMISING if missed in 2 or more of 4 "
      "with the decider absent from every tool result before the write). Only the target platform's own batch prices a lever.")
    w("3. **Add evidence as you measure.** `add-evidence --id X --model M --project P --universe U --harness H --missed a --measured b --source <saved file>` "
      "(add `--quote` with the source's words, `--setting` for a simulator setting, `--date`). It appends the row, updates `last_measured`, and sets a "
      "provisional status for a new context from the rate band (wall at 0.85 or more, partial above 0.21, else caught); confirm it with `set-status`. "
      "Then `validate` and `render`.")
    w("4. **Retire honestly.** `set-status --id X --model M --project P --status dead --basis \"<why, with the measurement>\"`. Dead is per context: "
      "it never deletes the entry or its evidence, and a new model makes it untested again. Never delete an evidence row; superseded rows stay.")
    w("5. **Never carry a price across models** (entry `earlier-model-card-as-price`: the same page-depth miss measured 0.875 on Opus 4.8 and 0.44 on Opus 5.5).")
    w("")
    # summary
    cnt = collections.Counter(e["family"] for e in E)
    w("## Summary")
    w("")
    ctxs = collections.Counter((s["model"], s["project"]) for e in E for s in e.get("status_by_context", []))
    w("Entries: %d (%s). Contexts with status rows: %s." % (len(E), ", ".join("%s %d" % (t, sum(1 for e in E if e["tier"] == t)) for t in TIERS),
      "; ".join("%s / %s (%d)" % (m, p, n) for (m, p), n in ctxs.most_common())))
    w("")
    (m0, p0) = ctxs.most_common(1)[0][0] if ctxs else ("claude-opus-5-5", "harmonygames")  # the best-evidenced context
    w("Status counts below are for the best-evidenced context, %s on %s; `status` gives any other." % (m0, p0))
    w("")
    w("| Family (access path) | Entries | " + " | ".join(STATUSES) + " |")
    w("|---|---|" + "---|" * len(STATUSES))
    for fam in bank["families"]:
        es = [e for e in E if e["family"] == fam]
        if not es:
            continue
        sc = collections.Counter((status_in(e, m0, p0) or {"status": "untested"})["status"] for e in es)
        w("| %s | %d | %s |" % (fam, len(es), " | ".join(str(sc.get(s, 0)) for s in STATUSES)))
    w("")
    w("Status legend: " + "; ".join("**%s**: %s" % (k, v) for k, v in bank["statuses"].items()))
    w("")
    w("Harness legend: " + "; ".join("**%s**: %s" % (k, v) for k, v in bank.get("harnesses", {}).items()))
    w("")
    # families
    for fam, desc in bank["families"].items():
        es = [e for e in E if e["family"] == fam]
        if not es:
            continue
        w("## %s" % fam)
        w("")
        w(desc)
        w("")
        full = [e for e in es if e["tier"] == "core" and e.get("origin") == "curated"]
        compact = [e for e in es if e not in full]
        for e in full:
            render_entry(e, w)
        if compact:
            w("**Other %s entries** (imported registry rows, paper and benchmark pools; full fields in `bank.json`):" % fam)
            w("")
            w("| Id | Name | Tier | Status by context | Evidence | Source |")
            w("|---|---|---|---|---|---|")
            for e in compact:
                st = "; ".join("%s/%s: %s" % (s["model"], s["project"], s["status"]) for s in e.get("status_by_context", [])) or "untested everywhere"
                evs = "; ".join("%s %s %s" % (v["harness"], fmt_n(v), fmt_rate(v)) for v in e.get("evidence", [])) or "none (paper only)"
                w("| `%s` | %s | %s | %s | %s | %s |" % (e["id"], short(e["name"], 90), e["tier"], esc(st), short(evs, 120), esc(e["sources"][0])))
            w("")
    w("## Contradictions between sources")
    w("")
    for c in bank.get("contradictions", []):
        w("- " + c)
    w("")
    w("## Harness and fidelity notes")
    w("")
    for c in bank.get("harness_notes", []):
        w("- " + c)
    w("")
    w("## Sources migrated")
    w("")
    w("| Source | What | Model | Date |")
    w("|---|---|---|---|")
    for s in bank.get("sources_migrated", []):
        w("| `%s` | %s | %s | %s |" % (s["path"], esc(s["what"]), esc(s.get("model")), esc(s.get("date") or "not stated")))
    w("")
    return "\n".join(L)


def render_entry(e, w):
    w("### %s" % e["name"])
    w("")
    meta = "`%s` · family %s" % (e["id"], e["family"])
    if e.get("secondary_families"):
        meta += " (also %s)" % ", ".join(e["secondary_families"])
    if e.get("subfamily"):
        meta += " · subfamily %s" % e["subfamily"]
    meta += " · portability **%s**" % e["portability"]["class"]
    w(meta)
    w("")
    if e.get("aliases"):
        w("Aliases: " + ", ".join("`%s`" % a for a in e["aliases"]))
        w("")
    w("**Mechanism.** " + e["mechanism"])
    w("")
    w("| Model | Project | Status | As of | Basis | Source verdict |")
    w("|---|---|---|---|---|---|")
    if e.get("status_by_context"):
        for s in e["status_by_context"]:
            w("| %s | %s | **%s** | %s | %s | %s |" % (esc(s["model"]), esc(s["project"]), s["status"], esc(s.get("as_of") or "not stated"), short(s.get("basis"), 220), short(s.get("source_verdict"), 120)))
    else:
        w("| any | any | **untested** | — | no status row | — |")
    w("")
    if e.get("evidence"):
        w("| Model | Harness (setting) | Project · universe | Task | Date | Missed/measured | Rate | What the source says | Source |")
        w("|---|---|---|---|---|---|---|---|---|")
        for v in e["evidence"]:
            h = v["harness"] + (" (%s)" % v["setting"] if v.get("setting") else "")
            flag = "" if v.get("valid", True) else " **[invalid measurement]**"
            q = short(v.get("quote"), 200) + flag + (" — " + short(v["note"], 140) if v.get("note") else "")
            w("| %s | %s | %s · %s | %s | %s | %s | %s | %s | `%s` |" % (esc(v["model"]), esc(h), esc(v["project"]), esc(v["universe"]), esc(v.get("task") or "—"),
              esc(v.get("date") or "not stated"), fmt_n(v), fmt_rate(v), q, esc(v["source"])))
        w("")
    else:
        w("Evidence: none (paper only).")
        w("")
    w("**Fairness conditions.** " + " ".join(e["fairness_conditions"]))
    w("")
    w("**Placement.** " + e["placement"])
    w("")
    if e.get("dies_when"):
        w("**Dies when.** " + "; ".join(e["dies_when"]) + ".")
        w("")
    htm = e["how_to_measure"]
    w("**How to measure.** Pre-seed: %s Rollout probe: %s" % (htm["pre_seed"], htm["rollout_probe"]))
    w("")
    w("**Portability.** %s" % e["portability"].get("note", ""))
    w("")
    lm = e.get("last_measured")
    w("**Last measured.** %s" % ("%s, %s" % (lm["model"], lm.get("date") or "date not stated") if lm else "never"))
    if e.get("project_params"):
        for p, params in e["project_params"].items():
            if params:
                w("")
                w("**Project parameters (%s).** %s" % (p, "; ".join("%s: %s" % (k, v) for k, v in params.items())))
    for n in e.get("notes") or []:
        w("")
        w("> " + n)
    if e.get("related"):
        w("")
        w("Related: " + ", ".join("`%s`" % r for r in e["related"]))
    w("")
    w("Sources: " + ", ".join("`%s`" % s for s in e["sources"]))
    w("")


# ----------------------------------------------------------------- commands
def cmd_add_evidence(bank, a):
    E = by_id(bank)
    if a.id not in E:
        raise SystemExit("ERROR: no entry %r" % a.id)
    e = E[a.id]
    missed = None if a.missed is None else (float(a.missed) if "." in a.missed else int(a.missed))
    measured = None if a.measured is None else int(a.measured)
    rate = a.rate if a.rate is not None else (round(missed / measured, 3) if missed is not None and measured else None)
    kind = {"paper": "literature", "benchmark-mining": "benchmark-mined", "habit-count": "habit-count", "guide": "guide"}.get(a.harness, "measured")
    date = a.date or datetime.date.today().isoformat()
    ev = {"model": a.model, "harness": a.harness, "setting": a.setting, "platform": a.platform, "project": a.project,
          "universe": a.universe, "task": a.task, "date": date, "date_basis": "stated by add-evidence",
          "runs_missed": missed, "runs_measured": measured, "unit": a.unit or ("records" if a.harness == "habit-count" else "runs"),
          "rate": rate, "kind": kind, "valid": True, "quote": a.quote, "note": a.note, "source": a.source}
    ev = {k: v for k, v in ev.items() if v is not None}
    e.setdefault("evidence", []).append(ev)
    e["last_measured"] = compute_last_measured(e)
    if "paper_only" in e:
        e["paper_only"] = not any(x.get("kind") in MEASURED_KINDS for x in e["evidence"])
    if e.get("tier") == "paper-pool" and kind in MEASURED_KINDS:
        e["tier"] = "core"
    s = status_in(e, a.model, a.project)
    if a.status:
        upsert_status(e, a.model, a.project, a.status, a.basis or "set by add-evidence", a.universe, date)
    elif s is None and kind in MEASURED_KINDS:
        upsert_status(e, a.model, a.project, band(rate), "provisional from add-evidence (rate band); confirm with set-status", a.universe, date)
    return e


def upsert_status(e, model, project, status, basis, universe=None, as_of=None, verdict=None):
    if status not in STATUSES:
        raise SystemExit("ERROR: status %r not in %s" % (status, STATUSES))
    s = status_in(e, model, project)
    row = {"model": model, "project": project, "status": status, "as_of": as_of or datetime.date.today().isoformat(), "basis": basis}
    if universe:
        row["universe"] = universe
    if verdict:
        row["source_verdict"] = verdict
    if s is None:
        e.setdefault("status_by_context", []).append(row)
    else:
        prev = {k: s.get(k) for k in ("status", "as_of", "basis")}
        s.clear()
        s.update(row)
        s["previous"] = prev


def cmd_status(bank, a):
    groups = collections.defaultdict(list)
    for e in bank["entries"]:
        if a.family and e["family"] != a.family:
            continue
        if a.tier and e["tier"] != a.tier:
            continue
        s = status_in(e, a.model, a.project)
        groups[s["status"] if s else "untested"].append((e, s))
    out = []
    out.append("Context: model=%s project=%s" % (a.model, a.project))
    for st in STATUSES:
        rows = groups.get(st, [])
        if st == "untested" and a.show != "all" and a.show != "untested":
            out.append("untested: %d entries (use --show untested to list them with their priors)" % len(rows))
            continue
        out.append("%s: %d" % (st, len(rows)))
        for e, s in rows:
            if s:
                out.append("  %-48s %-20s %s" % (e["id"], e["family"], (s.get("basis") or "")[:110]))
            else:
                pri = "; ".join("%s/%s=%s" % (x["model"], x["project"], x["status"]) for x in e.get("status_by_context", []))
                if not pri:
                    pri = "no prior (paper only)" if e.get("paper_only") else "no status anywhere"
                out.append("  %-48s %-20s prior: %s" % (e["id"], e["family"], pri[:110]))
    return "\n".join(out)


def cmd_retest_due(bank, a):
    priors, paper = [], []
    for e in bank["entries"]:
        if a.project and not any(ev.get("project") == a.project for ev in e.get("evidence", [])) and not any(s.get("project") == a.project for s in e.get("status_by_context", [])):
            continue
        ms = models_measured(e)
        if a.model in ms:
            continue
        if ms:
            priors.append((e, ms))
        else:
            paper.append(e)
    out = ["Never measured on %s%s: %d entries." % (a.model, (" (entries known to project %s)" % a.project) if a.project else "", len(priors) + len(paper)),
           "", "Measured on other models (re-validate these first; their statuses are priors):"]
    order = {"proven": 0, "wall": 1, "partial": 2, "caught": 3, "dead": 4, "untested": 5}
    priors.sort(key=lambda t: min([order.get(s["status"], 9) for s in t[0].get("status_by_context", [])] or [9]))
    for e, ms in priors:
        st = "; ".join("%s/%s=%s" % (s["model"], s["project"], s["status"]) for s in e.get("status_by_context", []))
        out.append("  %-48s %-20s measured on: %s | %s" % (e["id"], e["family"], ", ".join(sorted(ms)), st[:100]))
    out.append("")
    out.append("Never measured on any model (paper, benchmark or guide only): %d" % len(paper))
    for e in paper:
        out.append("  %-48s %-20s %s" % (e["id"], e["family"], e["tier"]))
    return "\n".join(out)


# ----------------------------------------------------------------- self-test
def self_test():
    fails = []
    n_checks = [0]

    def check(cond, msg):
        n_checks[0] += 1
        if not cond:
            fails.append(msg)

    base = {
        "schema_version": "1.0", "updated": "2026-11-15", "statuses": {s: s for s in STATUSES},
        "families": {"thread-reply": "t", "dm": "d"}, "harnesses": {}, "projects": {}, "contradictions": [], "harness_notes": [], "sources_migrated": [],
        "entries": [
            {"id": "a-lever", "name": "A lever", "aliases": ["X:1"], "family": "thread-reply", "secondary_families": [], "tier": "core", "origin": "curated",
             "mechanism": "Runs never open threads.", "fairness_conditions": ["fair"], "placement": "p", "dies_when": [],
             "how_to_measure": {"pre_seed": "replay", "rollout_probe": "probe"},
             "evidence": [{"model": "m1", "harness": "platform-batch", "project": "p1", "universe": "u1", "date": "2026-11-01", "runs_missed": 4, "runs_measured": 6, "rate": 0.667, "kind": "measured", "quote": "4/6", "source": "s"}],
             "status_by_context": [{"model": "m1", "project": "p1", "status": "partial", "as_of": "2026-11-01", "basis": "4/6"}],
             "portability": {"class": "universal", "note": "n"}, "last_measured": {"model": "m1", "date": "2026-11-01"}, "retest_due": "r",
             "paper_only": False, "project_params": {}, "sources": ["s"], "source_verdicts": [], "related": ["b-paper"], "notes": []},
            {"id": "b-paper", "name": "B paper", "aliases": ["X:2"], "family": "dm", "secondary_families": [], "tier": "paper-pool", "origin": "imported",
             "mechanism": "Paper idea.", "fairness_conditions": ["not recorded in source"], "placement": "p", "dies_when": [],
             "how_to_measure": {"pre_seed": "x", "rollout_probe": "y"}, "evidence": [], "status_by_context": [],
             "portability": {"class": "conditional", "note": "n"}, "last_measured": None, "retest_due": "r", "paper_only": True,
             "project_params": {}, "sources": ["s"], "source_verdicts": [], "related": [], "notes": []},
        ]}
    errs, warns = validate(base)
    check(not errs, "clean bank should validate: %s" % errs)
    bad = json.loads(json.dumps(base))
    bad["entries"][0]["evidence"][0]["runs_missed"] = 9
    bad["entries"][0]["family"] = "nope"
    bad["entries"][1]["related"] = ["ghost"]
    errs, _ = validate(bad)
    check(any("runs_missed 9 > runs_measured" in x for x in errs), "missed > measured must fail")
    check(any("family 'nope'" in x for x in errs), "unknown family must fail")
    check(any("related id 'ghost'" in x for x in errs), "dangling related must fail")
    # add-evidence on a new context gives a provisional status and updates last_measured
    ns = argparse.Namespace(id="a-lever", model="m2", project="p2", universe="u2", harness="local-sim", missed="3", measured="3",
                            source="saved/run.json", platform=None, date="2026-11-15", setting="f1", task="t", unit=None, quote="3/3",
                            note=None, rate=None, status=None, basis=None)
    cmd_add_evidence(base, ns)
    e = by_id(base)["a-lever"]
    check(status_in(e, "m2", "p2")["status"] == "wall", "3/3 should be provisional wall")
    check(e["last_measured"] == {"model": "m2", "date": "2026-11-15"}, "last_measured should move to m2")
    errs, _ = validate(base)
    check(not errs, "after add-evidence the bank should validate: %s" % errs)
    # paper entry gets evidence -> tier core, paper_only false
    ns2 = argparse.Namespace(**{**vars(ns), "id": "b-paper", "missed": "0", "measured": "4"})
    cmd_add_evidence(base, ns2)
    b = by_id(base)["b-paper"]
    check(b["tier"] == "core" and b["paper_only"] is False and status_in(b, "m2", "p2")["status"] == "caught", "paper entry should become core/caught")
    # status and retest-due
    out = cmd_status(base, argparse.Namespace(model="m1", project="p1", family=None, tier=None, show="all"))
    check("partial: 1" in out and "untested: 1" in out, "status m1/p1 should show 1 partial, 1 untested:\n" + out)
    out = cmd_retest_due(base, argparse.Namespace(model="m3", project=None))
    check("a-lever" in out and "b-paper" in out, "retest-due m3 should list both")
    out = cmd_retest_due(base, argparse.Namespace(model="m1", project=None))
    check("a-lever" not in out.split("Never measured on any model")[0].split("first")[1] and "b-paper" in out, "retest-due m1 should not list a-lever")
    # set-status retire
    upsert_status(e, "m1", "p1", "dead", "caught 4/4 in a new probe")
    check(status_in(e, "m1", "p1")["status"] == "dead" and status_in(e, "m1", "p1")["previous"]["status"] == "partial", "retire should keep previous")
    # render
    md = render(base)
    check("### A lever" in md and "| `b-paper` |" in md and "How a new project uses the bank" in md, "render should include full and compact entries")
    # round trip through a temp file
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "bank.json")
        save(base, p)
        check(load(p)["entries"][0]["id"] == "a-lever", "save/load round trip")
    # the real bank, if present
    if os.path.exists(DEFAULT_BANK):
        errs, _ = validate(load(DEFAULT_BANK))
        check(not errs, "real bank.json has %d errors, first: %s" % (len(errs), errs[:3]))
    if fails:
        print("SELF-TEST FAIL")
        for f in fails:
            print("  - " + f)
        return 1
    print("SELF-TEST PASS (%d checks)" % n_checks[0])
    return 0


# ----------------------------------------------------------------- main
def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--self-test" in argv:
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bank", default=DEFAULT_BANK)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate")
    r = sub.add_parser("render")
    r.add_argument("--out", default=DEFAULT_OUT)
    ad = sub.add_parser("add-evidence")
    for k in ("id", "model", "project", "universe", "harness", "source"):
        ad.add_argument("--" + k, required=True)
    ad.add_argument("--missed")
    ad.add_argument("--measured")
    ad.add_argument("--rate", type=float)
    for k in ("platform", "date", "setting", "task", "unit", "quote", "note", "basis"):
        ad.add_argument("--" + k)
    ad.add_argument("--status", choices=STATUSES)
    ad.add_argument("--render", action="store_true")
    ss = sub.add_parser("set-status")
    for k in ("id", "model", "project", "basis"):
        ss.add_argument("--" + k, required=True)
    ss.add_argument("--status", required=True, choices=STATUSES)
    ss.add_argument("--universe")
    ss.add_argument("--verdict")
    st = sub.add_parser("status")
    st.add_argument("--model", required=True)
    st.add_argument("--project", required=True)
    st.add_argument("--family")
    st.add_argument("--tier", choices=TIERS)
    st.add_argument("--show", choices=["untested", "all"])
    rt = sub.add_parser("retest-due")
    rt.add_argument("--model", required=True)
    rt.add_argument("--project")
    a = ap.parse_args(argv)
    bank = load(a.bank)
    if a.cmd == "validate":
        errs, warns = validate(bank)
        for x in warns:
            print("WARN  " + x)
        for x in errs:
            print("ERROR " + x)
        print("%s: %d entries, %d ERROR, %d WARN" % ("PASS" if not errs else "FAIL", len(bank["entries"]), len(errs), len(warns)))
        return 1 if errs else 0
    if a.cmd == "render":
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(render(bank))
        print("wrote %s (%d entries)" % (a.out, len(bank["entries"])))
        return 0
    if a.cmd in ("add-evidence", "set-status"):
        if a.cmd == "add-evidence":
            if a.harness not in HARNESSES:
                raise SystemExit("ERROR: harness %r not in %s" % (a.harness, HARNESSES))
            cmd_add_evidence(bank, a)
        else:
            E = by_id(bank)
            if a.id not in E:
                raise SystemExit("ERROR: no entry %r" % a.id)
            upsert_status(E[a.id], a.model, a.project, a.status, a.basis, a.universe, None, a.verdict)
        errs, _ = validate(bank)
        if errs:
            print("\n".join("ERROR " + x for x in errs))
            raise SystemExit("not saved: the change makes the bank invalid")
        save(bank, a.bank)
        print("saved %s" % a.bank)
        if getattr(a, "render", False):
            with open(DEFAULT_OUT, "w", encoding="utf-8") as f:
                f.write(render(bank))
            print("rendered %s" % DEFAULT_OUT)
        return 0
    if a.cmd == "status":
        print(cmd_status(bank, a))
        return 0
    if a.cmd == "retest-due":
        print(cmd_retest_due(bank, a))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())

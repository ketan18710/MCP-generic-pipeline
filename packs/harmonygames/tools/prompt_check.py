"""prompt_check: mechanical check of a task prompt, or one sentence of it, against the V2 prompt rules.

    python3 tools/prompt_check.py task/6_prompt.txt                         check the whole prompt
    python3 tools/prompt_check.py task/6_prompt.txt --sentences             one report per sentence
    python3 tools/prompt_check.py task/6_prompt.txt --facts task/findings/entity_ledger.md
    echo "the sentence you just wrote" | python3 tools/prompt_check.py -    check a single sentence
    python3 tools/prompt_check.py --self-test                               check the rules on built-in cases

Text rules only (docs/instructions/v2/05_prompt_writing.md sections 4.1, 4.2 and 08; 02_universe_and_tools.md
section 3): tool, parameter and MCP-server mentions (every tool name in reference/tool_catalog/*.json is
an ERROR), opaque IDs, relative dates (a weekday with no absolute date in its sentence, N days ago or
from now, within or in N hours, this morning, an ordinal day with no month), dates on or after the
clock (--universe-date), document formatting, enumerated steps, brief-style register, rulings typed into the
prompt instead of a seeded message (AGENTS.md §6, rule zero), contractions written without an apostrophe (an
ERROR under QC V17 row 5 and the user's ruling of 2026-11-07; only forms that are never an ordinary word, so not
'its', 'well', 'were', 'shell' or 'id'), and em or en dashes and curly quotes. With --facts, every
figure, date, ID, email, #channel, file name and person's name in the prompt must appear somewhere in
the facts file (the entity ledger is the usual one). People are recognised from the universe roster
(reference/prior/Persona_ACL_Roster.json), full names in the facts file, and the system word lists when
readable; if those lists are unreadable that is a counted warning, not a silent skip. NOTE lines are
context-dependent (a deadline after the clock, "the X tool") and do not count as warnings. The
judgement calls it cannot make are printed at the end. Exit code 1 when any ERROR is found. Standard
library only; Python 3.9.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

CLOCK = dt.date(2026, 2, 14)
SERVICES = r"slack|gmail|gdrive|drive|gdocs|docs|gsheets|sheets|gslides|slides|gcal|calendar|contacts|github|linear|trello|confluence|snowflake"
DAYS = r"monday|tuesday|wednesday|thursday|friday|saturday|sunday"
NUM = (r"(?:\d+|an?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|a few|few|a couple of"
       r"|couple of|several)")
UNIT = r"(?:minutes?|hours?|days?|weeks?|months?|years?)"
ORD = r"\d{1,2}(?:st|nd|rd|th)"
MONTHS = {m: i for i, m in enumerate(
    "jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}
MONTH_RE = r"(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"

# (pattern, level, label, flags). Checked per line so the formatting rules can anchor on ^.
RULES = [
    (rf"\b(?:{SERVICES})_[a-z0-9_]+\b", "ERROR", "MCP tool name (V2-05 'On naming tools': fail)", re.I),
    (r"\b[a-z]+_[a-z0-9]+_[a-z0-9_]+\b(?!\.\w)", "WARN", "snake_case token: a tool or parameter name?", 0),
    (r"\bmcp\b|\b(?:api|mcp)\s+server\b", "WARN", "names an MCP server (V2-05: non-fail)", re.I),
    (r"\bthe\s+[\w-]+\s+tool\b", "NOTE", "'the X tool' (V2-05: non-fail if X is a system; fine if X is a product)", re.I),
    (r"\bparameters?\b|\b\w+\s*=\s*\S+", "WARN", "parameter language", re.I),
    (r"\b[CDGUW](?=[A-Z0-9]*\d)[A-Z0-9]{8,11}\b", "ERROR", "Slack-style internal ID", 0),
    (r"\b(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{12,}\b", "ERROR", "hex record ID", 0),
    (r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", "ERROR", "UUID", re.I),
    (r"\b[a-z]{2,5}_[0-9a-f]{8,}\b", "ERROR", "prefixed internal ID", 0),
    (r"\[?\b[A-Z]+_\d{2,}_[A-Z_]+\b\]?|\[[A-Z_]+_\d+\]", "ERROR", "anonymised placeholder token", 0),
    (r"\b(?=\w*\d)(?=\w*[A-Za-z])\w{16,}\b", "ERROR", "opaque token a person would not type (V2-05 'Exact titles and values')", 0),
    (r"\b[A-Z]{2,6}-\d{1,5}\b", "WARN", "exact ticket ID (V2-05 4.1 red flag: would this person type it?)", 0),
    (r"(?<![\w#])#\d+\b", "WARN", "PR or issue number: would this person type it?", 0),
    (rf"\b(?:next|last|this|coming|past)\s+(?:week|month|quarter|year|weekend|{DAYS})\b", "WARN",
     "relative date (V2-02 section 3: write dates absolutely)", re.I),
    (r"\b(?:tomorrow|yesterday|today|tonight)\b", "WARN", "relative date (V2-02 section 3)", re.I),
    (rf"\bby\s+(?:{DAYS}|eod|eow|cob|end of (?:the )?(?:day|week|month))\b", "WARN", "relative deadline (V2-02 section 3)", re.I),
    (rf"\b{NUM}\s+{UNIT}\s+(?:ago|from now|later|earlier|back)\b", "WARN",
     "relative date: N units ago or from now (V2-02 section 3)", re.I),
    (rf"\b(?:within|in)\s+(?:the\s+(?:next|last|past)\s+)?{NUM}\s+{UNIT}\b", "WARN",
     "relative window: within or in N units (V2-02 section 3: give the date)", re.I),
    (r"\bthis\s+(?:morning|afternoon|evening)\b", "WARN", "relative time of day (V2-02 section 3)", re.I),
    (rf"\b(?:on|by|before|after|until|till|from|since|through|for)\s+the\s+{ORD}\b(?!\s+(?:of\s+)?{MONTH_RE}\b)"
     rf"|\bthe\s+{ORD}\b(?!\s+(?:of\s+)?{MONTH_RE}\b)(?=\s*(?:[.,;:!?)]|$))", "WARN",
     "ordinal day with no month (V2-02 section 3: write the full date)", re.I),
    (r"^\s*#{1,6}\s", "ERROR", "markdown heading (V2-05 4.2: never format it like a document)", 0),
    (r"^\s*[-*\u2022]\s+", "ERROR", "bullet list (V2-05 4.2)", 0),
    (r"^\s*\d+[.)]\s+", "ERROR", "numbered list (V2-05 4.1 red flag)", 0),
    (r"\*\*[^*]+\*\*|__[^_]+__|`[^`]+`", "ERROR", "markdown emphasis or code (V2-05 4.1 red flag)", 0),
    (r"^\s*(?:-{3,}|\*{3,}|_{3,})\s*$|^\s*>\s", "ERROR", "rule or blockquote (V2-05 4.1 red flag)", 0),
    (r"\b(?:first|second|third|fourth|fifth|finally|lastly)\s*,|\bstep\s*\d|\(\d\)", "WARN",
     "enumerated steps (V2-05 4.1 red flag)", re.I),
    (r"\bplease ensure\b|\bkindly\b|\bensure that\b|\bproceed to\b|\bit is (?:imperative|essential|important) that\b"
     r"|\bfurthermore\b|\bmoreover\b|\badditionally\b|\bin addition,|\bas per\b|\bat your earliest convenience\b"
     r"|\bplease conduct\b|\bconduct an? (?:comprehensive|thorough|full|detailed) (?:review|analysis|investigation|audit)\b"
     r"|\bcomprehensive review\b|\bacross all relevant\b",
     "WARN", "formal register (V2-05 4.1 red flag; TQG section 4 weak prompt)", re.I),
    (r"\bor (?:just )?(?:summari[sz]e|reply|send|tell|post|write)\b[^.?!]*\bif (?:that|it)['\u2019]?s easier\b"
     r"|\bwhichever (?:is )?easier\b|\bwherever makes sense\b|\bor whatever works\b",
     "WARN", "alternate deliverable: two runs could end in different final states (V2-05 section 07; TQG section 1)", re.I),
    (r"\byour task is\b|\byou are an? (?:ai|assistant|agent)\b|\b(?:deliverables?|requirements?|objective|context|constraints?)\s*:",
     "WARN", "brief or system-prompt framing, not a message from a colleague", re.I),
    (r"\bcount(?:s|ed|ing)?\b[^.?!\n]{0,60}?\bas\b(?!\s+(?:of|well|soon|long|much|many|far|follows)\b)"
     r"|\btreat(?:s|ed|ing)?\b[^.?!\n]{0,60}?\bas\b|\bonly count\b"
     r"|\b(?:doesn['\u2019]?t|does not|don['\u2019]?t|do not|won['\u2019]?t|will not|shouldn['\u2019]?t|should not)\s+count\b"
     r"|\b(?:takes?|took)\s+precedence\b|\boverrid(?:es?|den|ing)\b",
     "WARN", "ruling typed into the prompt: put it in a seeded message and point at it (AGENTS.md §6 rule zero; OC-59)",
     re.I),
    # The next six were measured on 15 prompts that passed /prompt and 8 that failed
    # (the 2026-10-21 prompt-lessons census, section 3, on branch v4-fast-sim; OC-74).
    (r"\b(?:go|going|went) (?:by|with) (?:the |whatever(?:['\u2019]?s| is) )?(?:latest|newest|most recent|newer|last)\b"
     r"|\b(?:latest|newest|most recent|newer) (?:one |thing |version |message |call )?(?:wins|counts|is (?:right|the one))\b"
     r"|\b(?:latest|newest) thing said or done\b|\b\w+ counts? too\b",
     "WARN", "ranking clause typed into the prompt ('go by the latest', 'X counts too'): it opens a fork; put the "
     "ranking in a seeded message (AGENTS.md §7; docs/BANK.md §3 D29; OC-59)", re.I),
    (r"\b(?:don['\u2019]?t|dont|do not|never) (?:trust|believe|rely on|take \w+ word)\b|\bdistrust\b"
     r"|\b(?:not|isn['\u2019]?t|isnt|aren['\u2019]?t|arent) (?:always )?(?:reliable|accurate|trustworthy|up to date)\b",
     "WARN", "tells the agent what to distrust: a ranking clause that sets one source against another (L1_005 fix9 "
     "UGT FAIL; OC-59)", re.I),
    (r"\b(?:say|mark|label|tag|note|put)\b[^.?!\n]{0,50}\b(?:if|whether)\b[^.?!\n]{0,40}"
     r"\b(?:done|shipped|live|fixed|broken|reverted|merged)\b[^.?!\n]{0,40}\bor\b",
     "WARN", "outcome label set in the prompt ('say if it's done, X or Y'): spec-sheet register; let the seeded "
     "request set the labels (V3 prompt Never list; task 007 runs 1 and 3)", re.I),
    (r"\b(?:careful|watch out|keep reading|don['\u2019]?t (?:stop|assume)|dont (?:stop|assume)"
     r"|might be (?:out ?dated|old|stale|wrong)|may have (?:changed|moved)|(?:just|recently) renamed"
     r"|even (?:if|though) (?:it|they|someone|the)\b)",
     "WARN", "hints at the trap (QC V17 row 5 Fail: 'riddles and trap hints'; V3 prompt Never list)", re.I),
    (r"\bthe answer (?:is|should be)\b|\bshould (?:total|add up to|come (?:out )?to)\b"
     r"|\byou should (?:find|get|end up with) \d|\bthere (?:should be|are) (?:exactly )?\d+ (?:of them|items|entries|rows)\b",
     "WARN", "answer-key clause (V3 prompt Never list)", re.I),
    (r"\b(?:is|was|are|were|been|keeps?|kept) (?:offline|timing out|flaky|rate[- ]?limited|unavailable|erroring)\b"
     r"|\b(?:went|is|was) down (?:for|since|again)\b|\b(?:retry|try again)\b[^.?!\n]{0,30}\b(?:if|until|when) (?:it|that|the)\b",
     "WARN", "announces an injected failure or a wait (V3 prompt Never list)", re.I),
    (r"\b(?:answer|reply to|respond to|deal with|handle|sort out|take care of)\b[^.?!\n]{0,20}"
     r"\b(?:their|his|her|any|all|every|whatever)\b[^.?!\n]{0,15}\b(?:quer(?:y|ies)|questions?|asks?|requests?|stuff)\b",
     "NOTE", "catch-all ask: each sub-question it pulls in needs a record that settles it (L1_006 fix2 UGT FAIL; "
     "docs/v3/PROMPT_CHECKLIST.md P13)", re.I),
    (r"[\u2013\u2014]", "WARN", "en or em dash (a person types '-' or a comma)", 0),
    (r"[\u2018\u2019\u201c\u201d]", "WARN", "curly quote (use straight quotes)", 0),
]

# Apostrophe-less contractions, ERROR under QC V17 row 5 (fails "spelling, grammar or punctuation errors"; Pass
# needs "clean, correctly spelled language") and the user's ruling of 2026-11-07 (casual lowercase stays,
# contractions keep their apostrophes). Only forms that are never an ordinary word: its, well, were, shell, id,
# ill, hell, wed, lets, hes, shes and whos are left out on purpose.
CONTRACTIONS = {
    "im": "i'm", "ive": "i've", "dont": "don't", "cant": "can't", "wont": "won't", "didnt": "didn't",
    "doesnt": "doesn't", "isnt": "isn't", "arent": "aren't", "wasnt": "wasn't", "werent": "weren't",
    "hasnt": "hasn't", "havent": "haven't", "hadnt": "hadn't", "couldnt": "couldn't", "shouldnt": "shouldn't",
    "wouldnt": "wouldn't", "mustnt": "mustn't", "neednt": "needn't", "aint": "ain't", "youre": "you're",
    "youve": "you've", "youll": "you'll", "youd": "you'd", "theyre": "they're", "theyve": "they've",
    "theyll": "they'll", "weve": "we've", "thats": "that's", "whats": "what's", "theres": "there's",
    "heres": "here's", "itll": "it'll", "couldve": "could've", "shouldve": "should've", "wouldve": "would've",
    "yall": "y'all",
}
CONTRACTION_LABEL = ("contraction without an apostrophe (QC V17 row 5 fails spelling and punctuation errors; user "
                     "ruling 2026-11-07: casual lowercase stays, contractions keep their apostrophes)")


def contraction_hits(line: str) -> list[str]:
    hits = sorted({m.group(0).lower() for m in re.finditer(r"\b[a-z]+\b", line, re.I)
                   if m.group(0).lower() in CONTRACTIONS})
    return [f"{w} -> {CONTRACTIONS[w]}" for w in hits]


MANUAL = """Manual checks (text rules cannot answer these; docs/v3/PROMPT_CHECKLIST.md has the full list):
  1. Unique ground truth is not yours to answer: the readings test is a gate before /prompt (OC-70:
     `qc_council.py readings task`, one round with fresh subagents, again only if the prompt or seed
     changes), and the same-chat follow-up to every portal review is the check after it
     (AGENTS.md §4; the portal review is the QC check, OC-81). Decision, writes, destination and
     contents must all match (docs/qc/UGT_GUIDE.md); a conflict is settled by a seeded record, not by
     another prompt sentence (AGENTS.md §6 rule zero; OC-59).
  2. Not pre-solved: no sentence states the root cause the agent is meant to find (V2-05 4.2).
  3. Load-bearing: delete each sentence in turn. If nothing else changes, cut it (V2-05 'On bolt-ons').
  4. Persona and competency: could the assigned persona plausibly send this, about this work?
  5. Depth: investigation and action, with evidence across two services at least, ideally three,
     each carrying real weight (V2-02 section 5).
  6. Discovery: does naming anything collapse the search to a single fetch (V2-05 section 06)?
  7. Every date that has already happened sits before {clock}, the universe date (OC-72); later
     dates are deadlines.
  8. Apostrophes the check cannot decide: "its" where it means "it is", and "well", "were", "id", "ill",
     "shell", "hell", "wed", "lets", "hes", "shes", "whos" used as contractions (QC V17 row 5; ruling
     2026-11-07)."""


def manual_text(clock: dt.date) -> str:
    return MANUAL.format(clock=f"{clock:%B} {clock.day}, {clock.year}")


ROSTER = Path(__file__).resolve().parent.parent / "reference/prior/Persona_ACL_Roster.json"
CATALOG = Path(__file__).resolve().parent.parent / "reference/tool_catalog"
TOOL_TOKEN = r"\b[a-z][a-z0-9]*(?:_[a-z0-9]+)+\b"


def load_tools(folder: Path = CATALOG) -> set:
    """Every tool name in the platform's tool catalog (reference/tool_catalog/*.json), lowercased."""
    names: set = set()
    for f in sorted(folder.glob("*.json")) if folder.is_dir() else []:
        try:
            data = json.loads(f.read_text())
        except (OSError, ValueError):
            continue
        if isinstance(data, list):
            names |= {t["name"].lower() for t in data if isinstance(t, dict) and isinstance(t.get("name"), str)}
    return names


def load_names() -> tuple[set, bool]:
    """First names to recognise in a prompt, and whether the system word lists could be read.

    The universe roster is always used. The system lists add names outside it, minus anything that
    is also an ordinary lowercase word, so "will" and "mark" are not read as people.
    """
    names: set = set()
    try:
        names |= {p["name"].split()[0].lower() for p in json.loads(ROSTER.read_text()) if p.get("name")}
    except (OSError, ValueError, KeyError, TypeError):
        pass
    base = Path("/usr/share/dict")
    try:
        proper = {w.strip().lower() for w in (base / "propernames").read_text().split()}
        common = {w.strip() for w in (base / "words").read_text().split() if w[:1].islower()}
    except OSError:
        return names, False
    return names | (proper - common), True


def dates_in(text: str) -> list[tuple[str, dt.date | None]]:
    out = []
    for m in re.finditer(r"\b(\d{4})-(\d{2})-(\d{2})\b", text):
        try:
            out.append((m.group(0), dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))))
        except ValueError:
            out.append((m.group(0), None))
    for m in re.finditer(rf"\b{MONTH_RE}\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?\b(?:,?\s+(\d{{4}}))?", text, re.I):
        year = int(m.group(3)) if m.group(3) else 2026
        try:
            out.append((m.group(0), dt.date(year, MONTHS[m.group(1)[:3].lower()], int(m.group(2)))))
        except ValueError:
            out.append((m.group(0), None))
    return out


def fact_tokens(text: str) -> list[str]:
    pats = [
        r"[\w.+-]+@[\w-]+\.[\w.]+",
        r"(?<![\w#])#[a-z][\w-]*",
        r"\b[A-Z]{2,6}-\d{1,5}\b",
        r"\b[\w-]+\.(?:docx?|xlsx?|pptx?|pdf|csv|md|txt|json)\b",
        r"\b\d+\.\d+\.\d+\b",
        r"\b\d{1,2}:\d{2}\b",
        r"\$[\d,]+(?:\.\d+)?|\b\d[\d,]*\.\d+%?|\b\d{2,}[\d,]*%?",
    ]
    seen, out = set(), []
    for p in pats:
        for m in re.finditer(p, text, re.I):
            tok = m.group(0).rstrip(".,")
            if tok.lower() not in seen:
                seen.add(tok.lower())
                out.append(tok)
    return out


def in_facts(token: str, facts: str, facts_flat: str) -> bool:
    t = token.lower()
    if t in facts or (t.startswith("#") and t[1:] in facts):
        return True
    flat = re.sub(r"[$,]", "", t)
    return bool(flat) and flat in facts_flat


def check(text: str, facts: str | None, names: set, tools: set | None = None) -> tuple[list, list, list]:
    """Returns errors, warnings and notes. Notes are context-dependent and do not count as warnings.
    tools: catalog tool names; any in the text is an ERROR (those the MCP-name pattern already caught
    are not reported twice)."""
    errors, warns, notes = [], [], []
    bucket = {"ERROR": errors, "WARN": warns, "NOTE": notes}
    for line in text.splitlines() or [text]:
        for pat, level, label, flags in RULES:
            hits = sorted({m.group(0).strip() for m in re.finditer(pat, line, flags | re.M)})
            if hits:
                bucket[level].append(f"{label}: {hits}")
        fixes = contraction_hits(line)
        if fixes:
            errors.append(f"{CONTRACTION_LABEL}: write {', '.join(fixes)}")
        if tools:
            found = sorted({w for w in re.findall(TOOL_TOKEN, line.lower())
                            if w in tools and not re.fullmatch(RULES[0][0], w, re.I)})
            if found:
                errors.append(f"tool name from reference/tool_catalog (V2-05 'On naming tools': fail): {found}")
    for s in sentences(text):
        if s.count(",") >= 4:
            notes.append(f"{s.count(',')} commas in one sentence: a list in prose reads as a spec sheet (task 007 "
                         "runs 1 and 3, L1_004-parallel run 3 failed Contrived; PROMPT_CHECKLIST P7)")
        if dates_in(s):
            continue
        days = sorted({m.group(0) for m in re.finditer(rf"\b(?:{DAYS})\b", s, re.I)
                       if not re.search(r"\b(?:next|last|this|coming|past|by)\s+$", s[:m.start()], re.I)})
        if days:
            warns.append(f"weekday with no absolute date in its sentence (V2-02 section 3: write the date): {days}")
    for raw, day in dates_in(text):
        if day is None:
            errors.append(f"not a real date: {raw!r}")
        elif day > CLOCK:
            notes.append(f"{raw!r} is after the clock: fine as a deadline, a failing error if the prompt says it "
                         "already happened (V2-08 section 2)")
    if facts is not None:
        facts_l = facts.lower()
        facts_flat = re.sub(r"[$,]", "", facts_l)
        for tok in fact_tokens(text):
            if not in_facts(tok, facts_l, facts_flat):
                errors.append(f"not in the facts file, verify against the universe: {tok!r}")
        for raw, day in dates_in(text):
            if day and day.isoformat() not in facts_l and raw.lower() not in facts_l:
                errors.append(f"date not in the facts file: {raw!r} ({day.isoformat()})")
        known = names | {n.lower() for n in re.findall(r"\b([A-Z][a-z]+) [A-Z][a-z]+\b", facts)}
        for w in sorted({w.lower() for w in re.findall(r"[A-Za-z]+", text)}):
            if w not in known:
                continue
            if w not in facts_l:
                errors.append(f"person's name not in the facts file: {w!r}")
            owners = sorted(set(re.findall(rf"\b{w.capitalize()} [A-Z][a-z]+\b", facts)))
            if len(owners) > 1:
                warns.append(f"{w!r} matches more than one person in the facts file: {owners} (V2-11 'Entity verification')")
    return errors, warns, notes


def sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]


def conditionals(text: str) -> int:
    return len(re.findall(r"\b(?:if|unless|otherwise|except|whether)\b", text, re.I))


# (text, level, label fragment, whether it must fire). One bad and one good case per rule added
# 2026-10-09, plus a few older rules as controls.
CASES = [
    ("Can you send it on sunday?", "WARN", "weekday with no absolute date", True),
    ("Book the call for Thursday afternoon.", "WARN", "weekday with no absolute date", True),
    ("Get it done before Monday.", "WARN", "weekday with no absolute date", True),
    ("Book the call for Friday 2026-02-20 at 14:00 UTC.", "WARN", "weekday with no absolute date", False),
    ("Book the call for Thursday, February 19.", "WARN", "weekday with no absolute date", False),
    ("They pinged us 3 days ago about it.", "WARN", "N units ago or from now", True),
    ("The window closes two weeks from now.", "WARN", "N units ago or from now", True),
    ("They pinged us on February 11 about it.", "WARN", "N units ago or from now", False),
    ("Get back to them within 48 hours.", "WARN", "relative window", True),
    ("Leonard wants it in a few days.", "WARN", "relative window", True),
    ("Leonard wants it by February 16, 2026.", "WARN", "relative window", False),
    ("Robert mentioned it this morning.", "WARN", "relative time of day", True),
    ("Robert mentioned it in his note on February 13.", "WARN", "relative time of day", False),
    ("We need the numbers by the 15th.", "WARN", "ordinal day with no month", True),
    ("Their test ends on the 20th.", "WARN", "ordinal day with no month", True),
    ("We need the numbers by the 15th of February.", "WARN", "ordinal day with no month", False),
    ("Check the 3rd screen in the pass.", "WARN", "ordinal day with no month", False),
    ("Use get_time to check the clock first.", "ERROR", "tool name from reference/tool_catalog", True),
    ("Check what time it is first.", "ERROR", "tool name from reference/tool_catalog", False),
    ("Run slack_send_message when done.", "ERROR", "MCP tool name", True),
    ("Count a draft as done when it has a link.", "WARN", "ruling typed into the prompt", True),
    ("Treat the CTO's comment as the final word.", "WARN", "ruling typed into the prompt", True),
    ("Only count screens that shipped.", "WARN", "ruling typed into the prompt", True),
    ("A test build doesn't count.", "WARN", "ruling typed into the prompt", True),
    ("Leonard's call takes precedence over the email.", "WARN", "ruling typed into the prompt", True),
    ("The owner's note overrides the checklist.", "WARN", "ruling typed into the prompt", True),
    ("Follow what the disclosure standard in #builds says.", "WARN", "ruling typed into the prompt", False),
    ("Can you count the screens we shipped as of February 13?", "WARN", "ruling typed into the prompt", False),
    ("The pass covers 28 screens \u2014 all of them.", "WARN", "en or em dash", True),
    ("The pass covers 28 screens, all of them.", "WARN", "en or em dash", False),
    ("Post it as \u201cfinal\u201d in the thread.", "WARN", "curly quote", True),
    ("Post it as \"final\" in the thread.", "WARN", "curly quote", False),
    ("Send it next week.", "WARN", "relative date (V2-02 section 3", True),
    ("its feb 14, 2026 and the pass is close.", "NOTE", "after the clock", False),
    ("the call is on feb 16, 2026.", "NOTE", "after the clock", True),
    ("## Steps", "ERROR", "markdown heading", True),
    ("Go by the latest thing said or done, commits count too.", "WARN", "ranking clause", True),
    ("Check the latest messages in #prototype first.", "WARN", "ranking clause", False),
    ("Don't trust what people said in Slack, check the code.", "WARN", "what to distrust", True),
    ("Arthur trusts your read on this one.", "WARN", "what to distrust", False),
    ("For each one say if its done, went the other way, or never started.", "WARN", "outcome label set", True),
    ("Say whether Leonard can make the call on February 16.", "WARN", "outcome label set", False),
    ("Careful, the file was just renamed.", "WARN", "hints at the trap", True),
    ("The file lives at the root of develop.", "WARN", "hints at the trap", False),
    ("im not sure why the numbers dont match, i cant tell.", "ERROR", "contraction without an apostrophe", True),
    ("ive asked twice and youre the one who isnt cc'd.", "ERROR", "contraction without an apostrophe", True),
    ("it doesnt add up and thats why i havent sent it.", "ERROR", "contraction without an apostrophe", True),
    ("they wasnt sure, theyre checking and whats left couldnt wait.", "ERROR",
     "contraction without an apostrophe", True),
    ("i'm not sure why the numbers don't match, i can't tell.", "ERROR", "contraction without an apostrophe", False),
    ("it's late, that's why i haven't sent it and you're cc'd.", "ERROR", "contraction without an apostrophe", False),
    ("The image is in the shared drive and the wontons are on Ivey's tab.", "ERROR",
     "contraction without an apostrophe", False),
    ("its owner said well, we were told the shell id was ill and lets go.", "ERROR",
     "contraction without an apostrophe", False),
    ("There should be 28 items in the end.", "WARN", "answer-key clause", True),
    ("The pass covers the 28 screens in the tracker.", "WARN", "answer-key clause", False),
    ("Linear keeps timing out, so retry if it fails.", "WARN", "announces an injected failure", True),
    ("Sales were down 10% in January.", "WARN", "announces an injected failure", False),
    ("Answer their queries in the thread.", "NOTE", "catch-all ask", True),
    ("Answer Owen's question about the April cost in the thread.", "NOTE", "catch-all ask", False),
    ("List the art, sound, code, copy, and build items.", "NOTE", "commas in one sentence", True),
    ("List the art and sound items.", "NOTE", "commas in one sentence", False),
]


def self_test() -> int:
    tools = load_tools()
    bad = []
    if "get_time" not in tools or "slack_send_message" not in tools:
        bad.append(f"the tool catalog should load from {CATALOG} ({len(tools)} names read)")
    for text, level, label, fires in CASES:
        errors, warns, notes = check(text, None, set(), tools)
        found = [x for x in {"ERROR": errors, "WARN": warns, "NOTE": notes}[level] if label in x]
        if bool(found) != fires:
            bad.append(f"{'missed' if fires else 'false hit'}: {label!r} on {text!r}; got {errors + warns}")
    errors, _, _ = check("dont wait, im on it", None, set(), tools)
    if not any("dont -> don't" in e and "im -> i'm" in e and "2026-11-07" in e and "V17 row 5" in e
               for e in errors):
        bad.append(f"the contraction ERROR should give each fix and cite QC V17 row 5 and the 2026-11-07 ruling: {errors}")
    errors, warns, _ = check("Use slack_send_message.", None, set(), tools)
    if len([e for e in errors if "slack_send_message" in e]) != 1:
        bad.append(f"a catalog tool name the MCP pattern catches should be reported once: {errors}")
    global CLOCK
    saved = CLOCK
    try:
        CLOCK = dt.date(2025, 10, 1)
        _, _, notes = check("Robert posted it on November 3, 2025.", None, set(), tools)
        if not any("after the clock" in x for x in notes):
            bad.append(f"--universe-date 2025-10-01 should put November 3, 2025 after the clock: {notes}")
    finally:
        CLOCK = saved
    if "gate before /prompt (OC-70" not in MANUAL or "AGENTS.md §4" not in MANUAL:
        bad.append("MANUAL item 1 should name the readings gate (OC-70) and the same-chat follow-up (AGENTS.md §4)")
    if "\"its\" where it means \"it is\"" not in MANUAL:
        bad.append("MANUAL item 8 should list the apostrophes the check cannot decide ('its' for 'it is')")
    if "October 1, 2025" not in manual_text(dt.date(2025, 10, 1)) or "February 14" in manual_text(dt.date(2025, 10, 1)):
        bad.append("MANUAL item 7 should print the --universe-date clock, not a fixed February 14")
    for b in bad:
        print(f"SELF-TEST FAIL  {b}")
    if bad:
        return 1
    print(f"SELF-TEST PASS  {len(CASES)} cases: weekdays with no date, N units ago or from now, within N "
          "hours, this morning, ordinal days with no month, catalog tool names (once each), rulings typed "
          "into the prompt, ranking clauses, distrust clauses, outcome label sets, trap hints, contractions "
          "without an apostrophe (ERROR with the fix, QC V17 row 5; 'its', 'well', 'were' and the like stay "
          "quiet), answer-key "
          "clauses, announced failures, catch-all asks and comma lists, em or en dashes and curly quotes fire on "
          "the bad case and stay quiet on the good one; older rules still fire; MANUAL item 1 is the readings "
          "gate and the same-chat follow-up; item 7 prints the --universe-date clock.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prompt", nargs="?", help="prompt file, or - for stdin")
    ap.add_argument("--facts", type=Path, help="text or markdown file holding every verified name, ID and figure")
    ap.add_argument("--sentences", action="store_true", help="report sentence by sentence")
    ap.add_argument("--universe-date", choices=("2025-10-01", "2026-02-14"), default="2026-02-14",
                    help="the assignment's V3 universe date (the clock); default 2026-02-14")
    ap.add_argument("--self-test", action="store_true", help="run the rules on built-in cases")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    global CLOCK
    CLOCK = dt.date.fromisoformat(args.universe_date)
    if not args.prompt:
        ap.error("give a prompt file, or - for stdin")

    text = sys.stdin.read() if args.prompt == "-" else Path(args.prompt).read_text()
    text = text.strip()
    facts = args.facts.read_text() if args.facts else None
    names, dict_ok = load_names()
    tools = load_tools()

    words = len(re.findall(r"\S+", text))
    parts = sentences(text)
    print(f"{args.prompt}: {words} words, {len(parts)} sentences")

    all_errors, all_warns = [], []
    if not tools:
        all_warns.append("catalog")
        print(f"WARN   no tool names read from {CATALOG}: only the MCP-name pattern checks tool names")
    if facts is not None and not dict_ok:
        all_warns.append("dict")
        print("WARN   /usr/share/dict is unreadable: only roster and facts-file names are recognised as people; "
              "check every other name by hand")
    if args.sentences:
        for n, s in enumerate(parts, 1):
            errors, warns, notes = check(s, facts, names, tools)
            all_errors += errors
            all_warns += warns
            status = "ERROR" if errors else ("WARN" if warns else "ok")
            print(f"\nS{n:<3} [{status}] {s}")
            for e in errors:
                print(f"       ERROR  {e}")
            for w in warns:
                print(f"       WARN   {w}")
            for x in notes:
                print(f"       NOTE   {x}")
    else:
        all_errors, warns, notes = check(text, facts, names, tools)
        all_warns += warns
        for e in all_errors:
            print("ERROR ", e)
        for w in warns:
            print("WARN  ", w)
        for x in notes:
            print("NOTE  ", x)
    if words > 250:
        all_warns.append("long")
        print(f"WARN   {words} words reads like a brief rather than a message (V2-05 4.1: 'unnaturally complete')")
    conds = conditionals(text)
    if conds >= 5:
        print(f"NOTE   {conds} conditionals (if, unless, otherwise, except, whether): stacked rules read as a spec "
              "(task 007 v5 and L1_004-parallel r11 failed Contrived; PROMPT_CHECKLIST P7)")

    print(f"\n{len(all_errors)} error(s), {len(all_warns)} warning(s)\n")
    print(manual_text(CLOCK))
    return 1 if all_errors else 0


if __name__ == "__main__":
    sys.exit(main())

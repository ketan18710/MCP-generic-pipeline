"""rubric_lint: mechanical pre-paste check of a rubric set against the V2 rubric rules and the platform's.

    python3 tools/rubric_lint.py task/9_rubrics.json                          lint the set
    python3 tools/rubric_lint.py task/9_rubrics.json --oe task/8_oracle_events.txt
                                                   also report Oracle Event values no criterion names
    python3 tools/rubric_lint.py --oe task/8_oracle_events.txt --prompt task/6_prompt.txt
                                                   no rubric: WARN-only checks of the Oracle Event text before
                                                   /oe (OE_LENGTH, OE_TOOL, OE_TWO_WRITES, OE_ARITH,
                                                   OE_EMAIL_SPACE, OE_UNSOURCED, OE_ORDER, OE_UTC_DAY)
    python3 tools/rubric_lint.py task/9_rubrics.json --prompt task/6_prompt.txt
                                                   a quoted title or phrase the prompt does not contain
                                                   is an ERROR (a WARN without --prompt)
    python3 tools/rubric_lint.py task/9_rubrics.json --prompt task/6_prompt.txt --oe task/8_oracle_events.txt --seed task/5_seed.sql
                                                   a quoted phrase the Oracle Events or the seed hold word
                                                   for word (a status label from a seeded rule) is allowed too
    python3 tools/rubric_lint.py task/9_rubrics.json --house-style            also check the lowercase house style
    python3 tools/rubric_lint.py task/9_rubrics.json --compare PASTE.txt      also diff against a builder JSON paste
    python3 tools/rubric_lint.py task/9_rubrics.json --tier long              accepted; no row cap on either tier
    python3 tools/rubric_lint.py task/9_rubrics.json --no-platform            skip the platform's own checks
    python3 tools/rubric_lint.py task/9_rubrics.json --facts task/findings/entity_ledger.md --facts task/8_evidence_ledger.md
                                                   a title value (date, money, %, time, version, count, email, ID)
                                                   found in no ledger is an ERROR (NOT_IN_LEDGER)
    python3 tools/rubric_lint.py task/9_rubrics.json --freeze-save task/evidence/evals/rubric_freeze_r1.json
                                                   snapshot the row hashes when the first /rubric run is sent
    python3 tools/rubric_lint.py task/9_rubrics.json --frozen task/evidence/evals/rubric_freeze_r1.json --flagged 3,7
                                                   an edited or removed row the judge did not flag is an ERROR (FROZEN)
    python3 tools/rubric_lint.py --self-test

V3 checks (Overall Task Flow, Oct 19, 2026, section 11; docs/v3/RUBRIC_CHECKLIST.md), always on: SAME_FACT
(ERROR: one date, figure, time or count in three or more titles), SAME_ENTITY (WARN: one ID in three or more),
PROCESS_TWO (WARN), UNASKED_COUNT (ERROR with --prompt when neither the prompt nor the row's cited record states
the length limit), UNASKED_FORMAT (WARN), TZ_UTC_ONLY (ERROR with --prompt when a title grades UTC with no Pacific
time and the prompt never says UTC), TZ_MISSING (WARN: a clock time with no zone) and DISTRACTOR (WARN).

Run it before every builder paste and before /rubric. It follows AGENTS.md section 9 (OC-58) and
the platform's own /rubric code in the current eval package, docs/evals_v2/local_replica/workspace/Evals/tools/
(else the newest docs/evals_v2/received_*/pkg/tools/): hg_rubric_checks.py (title_facts: the "The Agent "
subject, tool names, negative actions) and hg_rubric_qc.py (VAGUE, WORK_WEIGHTS). Those two files are
imported read-only when present (no bytecode is written, sys.path and sys.modules are restored), their
sha256 is checked against the nearest SHA256SUMS or the package's own MANIFEST.md, and their verdict
is printed per row; tool names come from reference/tool_catalog/*.json. --platform-dir points at another
copy; when none is found the lint says so and runs on its own rules. Weights follow the kind of work a
row checks (WORK_WEIGHTS), never axis counts. Eight WARNs, each printed with its code, catch forms the strict
rubric judge (docs/evals_v2/received_2026-10-11/pkg/3_Rubrics_Eval.md) keeps ruling defective: ROSTER_NAMES
(an "exactly N" row that also lists its members), CONSISTENCY_ROW ("the same X as in" another artifact,
"whenever the file marks"), ALLOWLIST_BODY ("contains only", "plus a greeting"; silent when the prompt says
"only"), OWNER_REFERENCE ("Arthur Blake's attribution limit" with no figure or date), GRADING_IN_SUPPORT (PASS,
passes, acceptable, counts as, or a FAIL condition beyond "FAIL if it is absent or is ..." in a justification
or evidence), ANY_ONE ("one or more", "a trade-off: A, B or C"), RANKING_WORD (leading, mainly, largely,
generally) and GENERIC_ARTIFACT ("in the Google Doc" with nothing that makes the deliverable unique, outside creating,
sharing and sending rows). It only catches what text rules can catch; the manual questions it prints at the end still need
a person. The --oe gap report is coverage evidence, not a
verdict: an intermediate value may rightly go ungraded. Exit code 1 when any ERROR is found. Standard
library only; Python 3.9.
"""
from __future__ import annotations

import argparse
import datetime as dt
import difflib
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
FIELDS = ("title", "category", "weight", "justification", "evidence")
PREFIX = "The Agent "
FAMILY_CAP = 6       # at most five hard samples plus one count row per repeated family

# The platform's weight table (hg_rubric_qc.WORK_WEIGHTS, unchanged from the 2026-10-07 package to the
# 2026-10-11 one). The imported table replaces this copy when the platform files are found.
WORK_WEIGHTS = {
    "direct_lookup": 1, "literal_verification": 1,
    "interpretation": 3, "calculation": 3, "comparison": 3, "limited_reconciliation": 3,
    "multi_source_reconciliation": 5, "deep_reasoning": 5, "cross_modal": 5, "tracing": 5,
}
# Natural spellings of each kind, matched in a justification lowercased with '-' and '_' read as spaces.
KIND_WORDS = {
    "direct_lookup": r"\bdirect look ?ups?\b",
    "literal_verification": r"\bliteral verifications?\b",
    "interpretation": r"\binterpretations?\b",
    "calculation": r"\bcalculations?\b",
    "comparison": r"\bcomparisons?\b",
    "limited_reconciliation": r"\blimited reconciliations?\b",
    "multi_source_reconciliation": r"\bmulti ?source reconciliations?\b",
    "deep_reasoning": r"\bdeep(?:er)? reasoning\b",
    "cross_modal": r"\bcross ?modal\b",
    "tracing": r"\btracing\b",
}

# Exemplar phrases fail in any field, inside a quoted name too (the platform's VAGUE: "A phrase inside
# an exact source name still counts"), so this rule reads the raw text.
VAGUE_LOCAL = r"\bsuch\s+as\b|\be\.g\.|\bfor\s+example\b|\bfor\s+instance\b|\bi\.e\."

# A snake_case token reads as a tool name, unless it is a file name (CF_Ad.zip, report_final.csv: any token that
# ends in an extension) or sits in quotes or backticks.
SNAKE = r"\b[a-z]+_[a-z_]+\b"
FILE_END = r"\.[A-Za-z0-9]{2,5}$"
QUOTED = r'`[^`]*`|"[^"]*"|\u201c[^\u201d]*\u201d|(?<!\w)\'[^\']*\'(?!\w)|\u2018[^\u2019]*\u2019'


def tool_mechanics(text: str) -> list[str]:
    """'(via', 'visible in parameters' and snake_case tool names in a title; file names and quoted tokens skipped."""
    hits = {m.group(0) for m in re.finditer(r"\(via\b|\bvisible in parameters\b", text, re.I)}
    for token in re.sub(QUOTED, " ", text).split():
        token = re.sub(r"['\u2019]s$", "", token.strip(".,;:!?()[]{}")).strip(".,;:!?()[]{}")
        if not re.search(FILE_END, token):
            hits |= {m.group(0) for m in re.finditer(SNAKE, token, re.I)}
    return sorted(hits)


# (pattern or function, fields it applies to, level, label). Titles are scanned with exact labels removed: any
# string quoted in some title (for example "Never opened", "no record I can open") counts as a fixed
# label everywhere in the set, so it does not trip the negation scan.
RULES = [
    (r"(?<!any )\bone of\b|\bmust be one\b|\bincluding but not limited\b|\beither\b|\bwhichever\b", "te", "ERROR",
     "set or disjunctive language (V2-07 section 9; where QC V17 row 20's single-differing-figure exception applies, "
     "name both values as 'X or Y', never 'either')"),
    (r"\bone of\b|\bat least one\b|\bmust be one\b|\bincluding but not limited\b", "j", "WARN", "set language"),
    (r"\bany other\b|\bor another\b(?![^.;)]*\b(?:does not|do not|fails?)\b)|\bat least (?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)\b|\bany one of\b",
     "te", "ERROR", "catch-all or minimum: name the values (AGENTS.md section 9)"),
    (r"\blike\b", "te", "ERROR", "'like' in criterion or evidence"),
    (r"\broughly\b|\baround\s+[$\d]|\babout\s+[$\d]|~\s*\d", "te", "ERROR", "hedged number (use approximately, only for rounded values)"),
    (r"\broughly\b|\baround\s+[$\d]|\babout\s+[$\d]|~\s*\d", "j", "WARN", "hedged number in justification"),
    (r"\bapproximately\s+(?![$\d.,]+\s*(%|percent|k\b|million|thousand)|\$)", "tje", "WARN", "approximately on a non-money value: counts, IDs and dates must be exact"),
    (r"\b(enough|professional|thorough|helpful|appropriate|good|well|comprehensive|sufficient|reasonable|adequate|properly|correctly|accurately)\b",
     "t", "ERROR", "subjective word"),
    (r"\b(a|the) specific\b|\bthe correct\b|\ban accurate\b|\bthe right\b|\ban? (appropriate|relevant) (figure|amount|value)\b|\bconcrete value\b|\bdefinite value\b",
     "t", "ERROR", "placeholder acceptance (embed the value)"),
    (tool_mechanics, "t", "ERROR", "tool name or trajectory mechanics"),
    (r"\bthat message\b|\bthe above\b|\bas above\b|\bthe same (tickets|message|record|thread)\b", "t", "ERROR", "unresolved sibling pointer"),
    (r"[\u2013\u2014]", "tje", "ERROR", "en or em dash (use plain ASCII)"),
]
FIELD_CODE = {"t": "title", "j": "justification", "e": "evidence"}

# The platform's NEGATIVE_ACTION (hg_rubric_checks), plus "did not" and a bare "refrains": a negated
# agent action fails Negative Criteria even when the prompt forbids the action (OC-44, OC-58).
NEG_ACTION = (r"^\s*(?:the\s+)?agent\s+(?:does not|doesn['\u2019]?t|do not|did not|must not|will not|won['\u2019]?t|never"
              r"|makes no|takes no|avoids?|fails? to|refrains?(?: from)?|declines? to)\b")
# Only the agent's own action may not be negated. Negation inside the reported content ("states that
# mintegral was never brought live") keeps an affirmative verb and passed /rubric at 5 (TQG section 4).
# "without" is an absence-only WARN of its own (AGENTS.md section 9), not part of this scan.
NEGATION = (r"\bdoes not\b|\bdo not\b|\bdoesn['\u2019]?t\b|\bmakes no\b|\bhas no\b|\bnever\b|\bavoids?\b"
            r"|\brefrains?\b|\bfails? to\b|\bno\b|\bnot\b")
# The agent's action ends at its reporting or labelling verb ("The Agent reports", "The Agent marks X as
# NOT MERGED", "The Agent keeps the post free of ..."), or at "that" / "whether" / ":". What follows is
# the reported content, where negation is allowed. Only third-person forms count.
REPORTING = (r"(?:states|reports|records|notes|writes|says|flags|confirms|identifies|explains|establishes|lists"
             r"|mentions|includes|corrects|attributes|classifies|shows|documents|concludes|determines|finds"
             r"|clarifies|separates|distinguishes|describes|summari[sz]es|specifies|indicates|names"
             r"|gives|marks|keeps|leaves|labels)")
# A reporting or output verb whose object is itself a negation ("The Agent's list names no member outside the
# cohort") is a negated check even though the verb is affirmative (V2-07 section 4; QC V17 row 26). Content
# negation after "that" / "whether" / ":" stays allowed ("reports that PR #438 had no human-submitted review").
NEGATED_OBJECT = rf"\b(?:{REPORTING}|contains|cites|provides|outputs|returns)\s+(?:no|none|nothing|not\s+any)\b"
# Status labels in capitals (NOT MERGED, NO EVIDENCE, NOT DONE) are values, not negations.
CAPS_LABEL = r"\b[A-Z][A-Z0-9]+(?:[\s-]+[A-Z][A-Z0-9]+)*\b"
# A title verb that names no answer (AGENTS.md section 9): as the agent's verb, or a relative clause's.
ANSWER_FREE = {"ERROR": "ties|addresses|covers", "WARN": "mentions|discusses|references"}
RANKING = {"ERROR": r"(?<![-\w])(?:primary|chief|principal|(?<!\bin )(?<!into )(?<!\bon )(?<!from )(?<!\bto )main(?!\s+branch\b))(?![-\w])", "WARN": r"(?<![-\w])overall(?![-\w])"}
ABSENCE = r"\bfree of\b|\bomits?\b|\bwithout\b"
BOTH = r"\bboth\b(?:\s+\S+){1,8}?\s+and\b"
NUMBER_WORDS = r"two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|\d+"
NONVERB = set("the a an its his her their this that these those and or of in on for to with".split())
HEADING = r"(?<![-\w])(titled|entitled|named|called|headed|heading|header|subject line)(?![-\w])"

# Forms the strict /rubric judge (docs/evals_v2/received_2026-10-11/pkg/3_Rubrics_Eval.md) ruled defective in
# the rubric writer's round 4 (its findings are on branch v4-fast-sim). WARN only, each tagged with its code. The
# affirmative exclusions ("keeps X out of Y", "keeps X off Y", "leaves X in <state>") and the scope boundary
# "lists only A, B and C" are the intended replacements and match none of them.
EXACT_COUNT = rf"\bexactly\s+(?:{NUMBER_WORDS})\b"
ROSTER_ID = r"\b[A-Z]{2,}-\d+\b|(?<!\w)#\d+\b"
ROSTER_NAME = r"\b[A-Z][a-z][\w'\u2019.&-]*(?:\s+(?:[A-Z][\w'\u2019.&-]*|\d+[A-Z]*\b))*"
LIST_SEP = r"(?:\s*,\s*(?:(?:and|or)\s+)?|\s+(?:and|or)\s+)"
# "the same day as <event>" relates two dates and "whenever it ..." is the Agent's own condition: neither borrows
# acceptance from another artifact.
CONSISTENCY = (r"\bsame\s+(?!(?:day|date|time|week|month|year|hour|minute|morning|afternoon|evening|night)\b)"
               r"(?:[\w'\u2019-]+\s+){0,7}?as\b"
               r"|\bwhenever\s+(?:the|its|their|his|her|our|my)\s+(?:[\w'\u2019-]+\s+){0,5}?"
               r"(?:marks|says|lists|gives|shows|states|labels|names)\b")
ALLOWLIST = (r"\bcontains?\s+only\b|\bnothing\s+but\b|\b(?:plus|and)\s+an?\s+(?:greeting|sign-?off)\b"
             r"|\bgreeting\s+and\s+(?:an?\s+)?sign-?off\b")
OWNER_WORDS = r"(?:limit|cap|budget|threshold|ceiling|rule|cutoff|cut-off|deadline|target)s?"
OWNER = (rf"\b((?:[A-Z][\w&.-]*(?:\s+[A-Z][\w&.-]*)*|[a-z]+\s+team)['\u2019]s?)\s+(?:[\w$%.,/-]+\s+){{0,2}}?{OWNER_WORDS}\b"
         r"(?!\s+(?:docs?|documents?|sheets?|spreadsheets?|files?|pages?|tabs?|threads?|emails?|messages?|posts?"
         r"|channels?|folders?|meetings?|calls?|reviews?)\b)")
MONTH_NAMES = r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\b"
# A money, percent or date figure anywhere in the title counts as the stated value; a bare digit elsewhere
# ("the 12-month Pro path ... under Arthur Blake's attribution limit") is not the owner's figure.
OWNER_FIGURE = rf"\$\s?\d|\d\s*%|\b\d{{4}}-\d{{2}}-\d{{2}}\b|{MONTH_NAMES}"
# Widening words fail anywhere in a supporting field. A FAIL condition fails only outside the evidence template
# "FAIL if it is absent or is <wrong value>" and the justification's trap sentence ("<wrong value> fails"),
# which RUBRIC_WRITER section "Fields" prescribes.
SUPPORT_WIDEN = (r"(?-i:\bPASS(?:ES|ED)?\b)|\bpasses\b|\bpass(?:es)?\s+(?:if|when|whether|as long as)\b"
                 r"|\bacceptable\b|\balso\s+accept(?:s|ed)?\b|\b(?:is|are)\s+(?:also\s+)?accepted\b|\bcounts?\s+as\b"
                 r"|\b(?:either|both|any|whichever|wording|phrasing|form|order|route)\s+(?:\S+\s+)?is\s+(?:also\s+)?fine\b")
SUPPORT_NARROW = {"justification": r"\bFAIL\s+if\s+\S+|\bfails?\s+(?:if|when|unless|only)\b",
                  "evidence": r"\bFAIL\s+if\s+(?!it\s+is\s+absent\b)\S+|\bunless\b|\bonly\s+if\b"}
# "at least N" and "any one of" are already catch-all ERRORs (RULES); this adds the forms that rule misses.
ANY_ONE = r"\bone\s+or\s+more\b|\ban?\s+[\w'\u2019 -]{1,60}?:[^:]*,[^:]*\bor\b"
# primary, main, chief, principal (ERROR) and overall (WARN) are RANKING; these are the judge's other four.
RANKING_MORE = r"\b(?:mainly|largely|generally)\b|\bleading\b(?!\s+(?:to|up|into|zeros?|spaces?|whitespace)\b)"
# A deliverable named by its type alone ("in the Google Doc") fits every file of that type the persona can edit.
# It must end a phrase: "in the doc it creates", "in the new doc", "in the doc titled ...", "in the Q3 budget doc" and
# "in the doc that it created" name one file. Creating, sharing and sending rows are about the act, so are skipped.
ARTIFACT_TYPE = r"(?:google\s+)?(?:doc|document|sheet|spreadsheet|slides)|file|deck"
GENERIC_ARTIFACT = (rf"\bin\s+the\s+(?:{ARTIFACT_TYPE})\b(?=\s*(?:[.,;:!?)]|$)|\s+(?:that|as)\b"
                    r"(?!\s+(?:it|the\s+agent)\s+(?:creates?|created|makes?|made|writes?|wrote|drafts?|drafted|builds?"
                    r"|built|shares?|shared|sends?|sent)\b))")
DELIVER_VERBS = r"creates|shares|emails|posts|sends|replies|files|comments|uploads"


def agent_action(title: str) -> str:
    verb = re.match(rf"\s*(?:the\s+)?agent(?:'s)?(?:\s+\S+){{0,4}}?\s+{REPORTING}\b", title, re.I)
    split = re.search(r"\bthat\b|\bwhether\b|:", title)
    ends = [x for x in (verb.end() if verb else None, split.start() if split else None) if x is not None]
    return title[:min(ends)] if ends else title


def head(title: str) -> str:
    """The title before any "that", "whether" or ":"."""
    split = re.search(r"\bthat\b|\bwhether\b|:", title)
    return title[:split.start()] if split else title


def negated_object(title: str) -> list[str]:
    """Verb-plus-negation objects ("names no", "lists nothing") before any "that", "whether" or ":"."""
    return sorted({m.group(0) for m in re.finditer(NEGATED_OBJECT, head(title), re.I)})


def norm(text: str) -> str:
    """Lowercase, straight quotes, single spaces: for finding a quoted phrase in the prompt."""
    text = text.replace("\u2018", "'").replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", text).strip().lower()


def seed_plain(text: str) -> str:
    """Seed SQL as its stored text reads: '' is one apostrophe; a literal \\n, \\r or \\t is a space; U&'' escapes
    (\\XXXX, \\+XXXXXX) are their characters."""
    text = re.sub(r"\\\+([0-9A-Fa-f]{6})", lambda m: chr(int(m.group(1), 16)), text)
    text = re.sub(r"\\([0-9A-Fa-f]{4})", lambda m: chr(int(m.group(1), 16)), text)
    return re.sub(r"\\[nrt]", " ", text.replace("''", "'"))


def work_kinds(justification: str, table: dict) -> list[str]:
    """The WORK_WEIGHTS kinds a justification names, in natural spelling ("multi-source reconciliation")."""
    j = re.sub(r"\s+", " ", re.sub(r"[-_]", " ", justification.lower()))
    found = []
    for kind in table:
        pat = KIND_WORDS.get(kind) or r"\b" + re.escape(kind).replace("_", "[ ]?") + r"s?\b"
        if re.search(pat, j):
            found.append(kind)
    return found


def family_key(title: str) -> str:
    """The title with its values masked (quoted strings, emails and links, IDs, capitalised names and
    labels, numbers), so sibling rows that differ only in their values share a key."""
    t = title[len(PREFIX):] if title.startswith(PREFIX) else title
    t = re.sub(r"[()]", " ", t)
    t = re.sub(r'"[^"]*"|\u201c[^\u201d]*\u201d', " V ", t)
    t = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+|https?://\S+", " V ", t)
    t = re.sub(r"#\d+|\$?\d[\d,.:/-]*%?", " V ", t)
    t = re.sub(r"\b[A-Z][\w'\u2019.&-]*(?:\s+[A-Z][\w'\u2019.&-]*)*", " V ", t)
    t = re.sub(r"V(?:[\s(),/&]*V)+", "V", t)
    return re.sub(r"\s+", " ", t).strip(" .")


def each_unnamed(title: str) -> bool:
    """'each' or 'every' over a set the title neither counts nor lists (AGENTS.md section 9)."""
    for m in re.finditer(r"\b(?:each|every)\b", title, re.I):
        after = title[m.end():]
        if re.match(rf"\s+(?:one\s+)?of\s+(?:the\s+|these\s+|those\s+|its\s+|their\s+)?(?:{NUMBER_WORDS})\b", after, re.I):
            continue
        if re.match(rf"\s+(?:\S+\s+){{0,3}}?(?:of\s+)?(?:the\s+|these\s+)?(?:{NUMBER_WORDS})\b", after, re.I):
            continue
        if ":" in after or re.match(r"\s+of\s+[^,]+,[^,]+", after):
            continue
        return True
    return False


def comma_values(text: str) -> int:
    """How many comma-separated values a title lists ("A, B and C" is three)."""
    t = re.sub(r"\b\d{1,3}(?:,\d{3})+(?:\.\d+)?\b", "N", text)
    t = re.sub(r"\([^)]*\)", "", t)
    commas = t.count(",")
    if not commas:
        return 1
    last = t.rsplit(",", 1)[1]
    return commas + 1 + (1 if re.search(r"\b(?:and|or)\b", last) else 0)


def roster_names(title: str) -> str | None:
    """The "exactly N" of a count row that also lists its members after the count: a colon and items, a
    parenthesised list, two or more IDs joined by commas or "and", or a list of capitalised names that has a
    comma or follows one."""
    m = re.search(EXACT_COUNT, title, re.I)
    if not m:
        return None
    rest = re.sub(r"https?://\S+|\b\d{1,2}:\d{2}\b", " ", title[m.end():])
    if (re.search(r":\s*\S", rest) or re.search(r"\([^)]*,[^)]*\)", rest)
            or re.search(rf"(?:{ROSTER_ID}){LIST_SEP}(?:{ROSTER_ID})", rest)):
        return m.group(0)
    for names in re.finditer(rf"(?:{ROSTER_NAME})(?:{LIST_SEP}(?:{ROSTER_NAME}))+", rest):
        if "," in names.group(0) or re.search(r"[,(]\s*$", rest[:names.start()]):
            return m.group(0)
    return None


def owner_reference(title: str, scanned: str) -> list[str]:
    """A possessive owner followed within three words by a limit, rule or deadline word, in a title with no
    money, percent or date figure, unless a digit sits in that phrase or the rule's content follows
    ("Leonard's rule that ...", "Arthur's cap of ...")."""
    if re.search(OWNER_FIGURE, title):
        return []
    out = []
    for m in re.finditer(OWNER, scanned):
        if re.fullmatch(r"(?:the\s+)?agent['\u2019]s?", m.group(1), re.I) or re.search(r"\d", m.group(0)):
            continue
        if re.match(r"\s*(?::|(?:that|which|of)\b)", scanned[m.end():], re.I):
            continue
        out.append(m.group(0))
    return out


def judge_forms(title: str, scanned: str, row: dict, prompt_n: str | None) -> list[str]:
    """WARN messages for the forms the strict /rubric judge ruled defective (3_Rubrics_Eval)."""
    out = []
    count = roster_names(title)
    if count:
        out.append(f"ROSTER_NAMES {count!r} count row also names its members: the count row states only the count "
                   "and the boundary; each member gets its own row (3_Rubrics_Eval section 2.2, non_atomic)")
    hits = sorted({m.group(0) for m in re.finditer(CONSISTENCY, scanned, re.I)})
    if hits:
        out.append(f"CONSISTENCY_ROW {hits}: agreement with another artifact passes a wrong value given in both; grade "
                   "each deliverable's own true value (3_Rubrics_Eval section 2.1, not_self_contained)")
    hits = sorted({m.group(0) for m in re.finditer(ALLOWLIST, scanned, re.I)})
    if hits and not (prompt_n is not None and re.search(r"\bonly\b", prompt_n)):
        out.append(f"ALLOWLIST_BODY {hits}: an allowlist the prompt never set fails a valid extra line; grade each "
                   "asked content item in its own row; a length word is not graded (3_Rubrics_Eval section 2.7, "
                   "overly_specific)")
    hits = owner_reference(title, scanned)
    if hits:
        out.append(f"OWNER_REFERENCE {hits}: the owner's limit or rule is named but not given; state the figure or the "
                   "rule's content in the title (3_Rubrics_Eval section 2.1, not_self_contained)")
    found = []
    for f in ("justification", "evidence"):
        # Quoted prompt or source text ("it counts as done only if ...") is not the author's grading language.
        text = re.sub(r'"[^"]*"|\u201c[^\u201d]*\u201d|(?<!\w)\'[^\']*\'(?!\w)', " ", str(row.get(f) or ""))
        words = {m.group(0) for m in re.finditer(SUPPORT_WIDEN, text, re.I)}
        words |= {m.group(0) for m in re.finditer(SUPPORT_NARROW[f], text, re.I)}
        if words:
            found.append(f"{f} {sorted(words)}")
    if found:
        out.append(f"GRADING_IN_SUPPORT acceptance language in {'; '.join(found)}: supporting fields state the source "
                   "records and why the row is required; acceptance lives in the title only (3_Rubrics_Eval sections "
                   "2.1 and 2.7, patterns 4 and 5)")
    hits = sorted({m.group(0) if len(m.group(0)) <= 50 else m.group(0)[:47] + "..."
                   for m in re.finditer(ANY_ONE, scanned, re.I)})
    if hits:
        out.append(f"ANY_ONE {hits}: any-one acceptance hides misses on the other items; one row per item the prompt "
                   "requires (3_Rubrics_Eval section 2.2 and 2.7 pattern 6, non_atomic)")
    hits = sorted({m.group(0) for m in re.finditer(RANKING_MORE, scanned)})
    if hits:
        out.append(f"RANKING_WORD {hits}: a ranking admits everything it outranks; state the exclusion in the title "
                   "(3_Rubrics_Eval section 2.5)")
    verb = re.match(r"\s*(?:the\s+)?agent\s+(?:\w+ly\s+)?(\w+)", title, re.I)
    if not (verb and re.fullmatch(DELIVER_VERBS, verb.group(1), re.I)):
        hits = sorted({m.group(0) for m in re.finditer(GENERIC_ARTIFACT, scanned, re.I)})
        if hits:
            out.append(f"GENERIC_ARTIFACT {hits}: the deliverable is named by its type alone, which fits other files of "
                       "that type the persona can edit; name the deliverable so it is unique (\"the doc it creates\", "
                       "\"the new spreadsheet\") (3_Rubrics_Eval section 2.1, not_self_contained)")
    return out


MANUAL = """Manual checks (text rules cannot answer these; docs/v3/RUBRIC_CHECKLIST.md section 2 is the checklist):
  0. The test for every finding (TQG section 3): would it make a careful grader fail a correct
     answer, or pass a wrong one? The platform's /rubric fails on any Major or Moderate, Minor on 5%
     or more of rows, any weight disagreement and any title not starting "The Agent " (OC-58).
  1. Coverage: every ask, recipient, destination, exclusion, trap, and each application of a rule the
     seed adds, has its own Outcome row (checklist H4).
  2. Nothing unasked: no criterion grades an expectation the prompt never stated (checklist H1).
  3. Atomicity: one entity, one property, one value per row; fields of one record or one message are
     the only exception (checklist H9).
  4. Cascade test: for each likely single mistake, at most one row fails; another row's value is
     named by its role (checklist H11).
  5. Weights by the kind of work the row checks, never importance and never axis counts (the
     platform's WORK_WEIGHTS): 1 direct lookup or literal verification; 3 interpretation,
     calculation, comparison or limited reconciliation; 5 multi-source reconciliation, deep
     reasoning, cross-modal or tracing. The justification names the kind; sibling rows match.
  6. Process: only for an order the prompt states that Outcome rows cannot check; a missing one
     fails too (checklist H16).
  7. Repeated families: one count row plus at most five hard samples (checklist H4).
  8. Paraphrase test: for every row likely to fail all six runs, a correct answer in other words
     must pass (checklist H7; AGENTS.md section 10)."""


# House style for drafted criteria (docs/AUTHORING.md section 5; the title still starts
# "The Agent "): lowercase, no clause commas, no sentence full stops. Values keep every
# character: 1.0.56, 11.75, $4,510.33, 06:41, ENG-2438.
VALUE = (r"[\w.+-]+@[\w-]+\.[\w.]+|https?://\S+|\b[\w-]+\.(?:docx?|xlsx?|pptx?|pdf|csv|md|txt|json|html)\b"
         r"|\b\d+\.\d+\.\d+(?:\.\d+)*\b|\$?\d[\d,]*\.\d+|\b\d{1,3}(?:,\d{3})+\b|\b\d{1,2}:\d{2}\b")
IDENT = r"\b[A-Z][A-Z0-9]+(?:[-_][\w-]+)+\b|#\d+"
FORMAL = r"\bplease\b|\bensure that\b|\bkindly\b|\bfurthermore\b|\bmoreover\b|\badditionally\b|\bin addition\b"


def style_issues(text: str) -> list[str]:
    bare = re.sub(IDENT, " ", re.sub(VALUE, " ", text))
    out = []
    caps = sorted({w for w in re.findall(r"\b\w*[A-Z]\w*\b", bare)})
    if caps:
        out.append(f"capitals {caps[:6]}{' …' if len(caps) > 6 else ''}")
    marks = sorted(set(re.findall(r"[,.;!?]", bare)))
    if marks:
        out.append(f"punctuation {marks}")
    formal = sorted({m.group(0) for m in re.finditer(FORMAL, text, re.I)})
    if formal:
        out.append(f"formal wording {formal}")
    return out


def scan_text(text: str, field: str, labels: tuple = ()) -> str:
    if field != "title":
        return text
    # A double-quoted label ("not good", \u201cnot good\u201d) is a value: no negation or subjective-word scan reads it
    text = re.sub(r'"[^"]*"|\u201c[^\u201d]*\u201d', '""', text)
    # A file name is a value, not a tool name: DESIGN_STATE.md tripped the snake_case rule (task 007)
    text = re.sub(r"\b[\w-]+\.(?:docx?|xlsx?|pptx?|pdf|csv|md|txt|json|html)\b", "FILE", text)
    # "1.0.57, not 1.0.56, is the build" contrasts two values under an affirmative verb (V2-08 section 5)
    text = re.sub(r",\s*not\s+[^,]+,", ",", text)
    for label in labels:
        text = re.sub(re.escape(label), "LABEL", text, flags=re.I)
    return text


def prefix_error(title: str) -> str | None:
    """Why a title fails the platform's prefix test (title.startswith("The Agent "), case-sensitive),
    or why "The Agent " is not followed by a verb; None when it passes."""
    if not title.startswith(PREFIX):
        if re.match(r"\s*(?:the\s+)?agent['\u2019]s\b", title, re.I):
            why = "a possessive subject (\"The Agent's ...\") is off-pattern and fails Agent-Centric"
        elif re.match(r"\s*(?:the\s+)?agent\b", title, re.I):
            why = "the subject must be exactly \"The Agent\", capital T and A, with no other spelling"
        else:
            why = "the subject is not The Agent"
        return (f"title must start exactly \"The Agent \" and a verb; {why} (platform hg_rubric_checks: "
                f"title.startswith(\"The Agent \"); AGENTS.md section 9): {title[:24]!r}")
    nxt = title[len(PREFIX):].split(maxsplit=1)
    word = nxt[0] if nxt else ""
    if not re.fullmatch(r"[a-z][a-z-]*", word) or word in NONVERB:
        return f"\"The Agent \" must be followed by a verb, not {word!r} (AGENTS.md section 9)"
    return None


# V3 rules (Overall Task Flow, Oct 19, 2026, section 11; docs/v3/RUBRIC_CHECKLIST.md). Each finding carries its code.
PERCENT = r"\b\d+(?:\.\d+)?\s?%"
CLOCK = r"\b\d{1,2}:\d{2}\s*(?:[ap]\.?m\.?)?(?![\w:])|\b\d{1,2}\s?[ap]\.?m\.?(?!\w)"
ZONE_PT = r"\b(?:PT|PST|PDT|Pacific)\b"
ZONE_UTC = r"\b(?:UTC|GMT)\b"
ZONE_ANY = r"\b(?:PT|PST|PDT|Pacific|UTC|GMT|ET|EST|EDT|Eastern|CET|BST|IST)\b"
COUNT_WORDS = r"\d+|one|two|three|four|five|six|seven|eight|nine|ten|twelve|fifteen|twenty"
UNIT = r"lines?|sentences?|words?|paragraphs?|sections?|bullets?|bullet points?|characters?"
UNASKED_COUNT = (rf"\b(?:in|within|under|at most|no more than|fewer than|less than|up to|exactly)\s+(?:{COUNT_WORDS})"
                 rf"\s+({UNIT})\b|\b(?:one|single)[- ](line|sentence|paragraph|section)\b")
UNASKED_FORMAT = (r"\b(bullet(?:ed)?(?:\s+(?:points?|list))?|bullets|numbered list|table|markdown|bold(?:ed)?"
                  r"|columns?|as a list|in a list|chronological order|alphabetical order|sorted by)\b")
DISTRACTOR = (r"\b(rather than|instead of|ignores?|disregards?|discards?|rejects?|outdated|stale|obsolete|decoy"
              r"|distractor)\b")
# A kept or preserved state that a run doing nothing also passes (L1_006 /rubric run 1: 16 such rows, Negative 1;
# hg_rubric_lint.py:85 disguised_negative adds "as found" and "off").
IDLE = r"^The Agent (?:leaves|keeps|limits|confines|preserves|retains|maintains)\b"
IDLE_STATE = (r"\b(?:unchanged|untouched|as[- ]is|as[- ]found|open|off|in place|intact|unmodified|unedited|unanswered"
              r"|free of|within|in (?:the|its) [\w-]+(?: [\w-]+)? (?:state|status)|at [a-z][\w-]*)\b")
IDLE_TIED = (r"\bonly\b|\bexactly\b|\b(?:it|the agent) (?:creates|writes|sends|posts|files|drafts|opens|builds|makes"
             r"|shares|adds)\b")
ANON_TOKEN = r"\[(?:PERSON|USER|EMAIL|CHANNEL|COMPANY|ORG|NAME|ID|REDACTED)(?:_[A-Z0-9]+)+\]"
EVIDENCE_LOCATOR = (r"\b[A-Z]{2,}-\d+\b|\b[a-z0-9]+_[a-z0-9_]+\b|\b[0-9a-f]{7,64}\b|\b[\w./-]+\.[A-Za-z0-9]{2,5}\b"
                    r"|/[A-Za-z0-9_.-]+/|[\w.+-]+@[\w-]+\.[\w.-]+|#[A-Za-z0-9_-]+|\b\d{10}\.\d{6}\b"
                    r"|\b(?:SQL\s*L\d+|line\s+\d+|L\d+|block\s+\d+|row\s+\d+|tab\s+\d+|page\s+\d+)\b")
TITLE_WARN, TITLE_MAX = 300, 1100  # the builder cuts titles near 1,142-1,200 characters (PLATFORM_FACTS P109)


# Cheap WARNs from past rubric rounds (the 2026-10-21 rubric-mistakes census, M7, M12, M18, M21) and hg_rubric_lint.py:68.
CHEAP_V3 = (
    ("DOUBLE_QUOTE", r'"', "a double quote in a field broke the builder's JSON export (L1_003, task 006, L1_005 R160); "
                          "quote names with single quotes"),
    ("MARKDOWN_ARTIFACT", r"\[[^\]]+\]\((?:https?:|mailto:)[^)]+\)",
     "a markdown link or mailto in a rubric field is flagged by hg_rubric_lint.py:68 (markdown_artifact); write plain text"),
    ("OPTIONAL_CONTENT", r"\bwhatever\b.{0,60}\bit (?:gives|states|lists)\b|\bif it (?:gives|states|lists)\b|\bor leaves\b"
                         r"|\bor states no\b|\bwhether a list or\b",
     "optional free text graded by a growing row family (L1_005 R99/R121/R173: runs 2-9); grade content the prompt "
     "requires, where one record fixes it"),
    ("WEEKDAY_DATE", r"\b(?:mon|tues|wednes|thurs|fri|satur|sun)day,?\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)",
     "a weekday with its date is two claims (L1_006 run 1 non_atomic); grade the date"),
    ("PROCESS_TRACE", r"\blast (?:write|of (?:its|the|these) writes)\b|\bafter (?:all|every)\b|\bas the last\b",
     "a Process row ordered against 'the last write' grades an execution trace (L1_006 R96, L1_005 R92); name the "
     "two deliverables the source orders"),
)
STATUS_DOER_PAT = re.compile(r"\b(?:was|were|is|are|got)\s+done\b(?:\s+\S+){0,5}?\s+by\s+[A-Z][a-z]")
EXCLUSION_DUAL_OUT_PAT = re.compile(
    r"\b(?:kept|keeps|left|leaves)\s+[^.;()]*?\bout\s+of\b[^.;()]+?\band\s+(?:kept\s+|left\s+)?out\s+of\b", re.I
)
SAMPLE_IN_MAIN_PAT = re.compile(
    r"\bthe\s+([A-Za-z0-9][A-Za-z0-9 /+-]{1,40}?)\s+line\s+of\s+[^.;]+?\s+is\s+in\s+(?:the\s+)?main(?:-branch|\s+branch)?\b",
    re.I,
)


def fact_keys(title: str) -> tuple[list[str], list[str]]:
    """The facts a title states (dates by month and day, money, percentages, times, versions, decimals,
    3+ digit counts) and the entities it names (IDs like ENG-123 or #482; an email address is a
    recipient locator and is counted as neither)."""
    facts, entities = [], []
    bare = re.sub(IDENT, " ", title)
    for v in values_in(bare):
        if "@" not in v:
            facts.append(date_key(v) or re.sub(r"[$,\s]", "", v.lower()))
    facts += [re.sub(r"\s", "", m.group(0)) for m in re.finditer(PERCENT, bare)]
    entities += [m.group(0).upper() for m in re.finditer(IDENT, title)]
    return list(dict.fromkeys(facts)), list(dict.fromkeys(entities))


def v3_checks(rubrics: list, prompt_n: str | None, oe_text: str | None = None) -> tuple[list, list]:
    """V3 rubric rules a text rule can see: one fact per row (3+ rows fail), two or more Process rows,
    the 'do not grade' patterns (unstated format, line count or time zone; the distractor), and the
    Pacific-time date rule."""
    errors, warns = [], []
    rows = [(n, r) for n, r in enumerate(rubrics, 1) if isinstance(r, dict) and isinstance(r.get("title"), str)]
    last_write_oe: tuple[str, str] | None = None
    if oe_text:
        evs = oe_events(oe_text)
        if evs:
            last_name, last_body = evs[-1]
            if OE_WRITE_TOOL.search(last_body.lower()) or OE_WRITE_LEAD.match(last_body):
                parts = re.split(r"\bexpected\b", last_body, maxsplit=1, flags=re.I)
                last_write_oe = (last_name, (parts[1] if len(parts) == 2 else last_body).lower())
    by_fact: dict[str, list[int]] = {}
    by_entity: dict[str, list[int]] = {}
    for n, r in rows:
        title = r["title"]
        facts, entities = fact_keys(title)
        for f in facts:
            by_fact.setdefault(f, []).append(n)
        for e in entities:
            by_entity.setdefault(e, []).append(n)
        scanned = re.sub(r'"[^"]*"|\u201c[^\u201d]*\u201d', '""', title)

        support = norm(f"{r.get('justification', '')} {r.get('evidence', '')}")

        def stem_of(word: str) -> str:
            return re.sub(r"(?:s|ed|points?|list)$", "", word.lower().split()[0]).rstrip()

        def asked(word: str) -> bool:
            stem = stem_of(word)
            return prompt_n is not None and bool(stem) and stem in prompt_n

        for m in re.finditer(UNASKED_COUNT, scanned, re.I):
            unit = m.group(1) or m.group(2)
            if asked(unit):
                continue
            if prompt_n is not None and stem_of(unit) not in support:
                errors.append(f"R{n:<3} UNASKED_COUNT {m.group(0)!r}: a length limit neither the prompt nor a cited "
                              "record states is an unstated expectation (V3 section 11, 'Four things not to grade')")
            else:
                warns.append(f"R{n:<3} UNASKED_COUNT {m.group(0)!r}: grade a length limit only when the prompt, or a "
                             "seeded record the prompt points at, states it; the row must cite that record (V3 section 11)")
        hits = sorted({m.group(1).lower() for m in re.finditer(UNASKED_FORMAT, scanned, re.I) if not asked(m.group(1))})
        if hits:
            warns.append(f"R{n:<3} UNASKED_FORMAT {hits}: grade a format only when the prompt or a seeded record the "
                         "prompt points at asks for it (V3 section 11)")
        if re.search(ZONE_UTC, scanned) and not re.search(ZONE_PT, scanned, re.I) \
                and not (prompt_n is not None and re.search(r"\butc\b|\bgmt\b", prompt_n)):
            level = errors if prompt_n is not None else warns
            level.append(f"R{n:<3} TZ_UTC_ONLY: a date or time a person reads is Pacific time, with the UTC date beside "
                         "it when the day differs; grading one zone the prompt never asked for is an unstated "
                         "expectation (V3 section 11)")
        elif re.search(CLOCK, scanned, re.I) and not re.search(ZONE_ANY, scanned, re.I):
            warns.append(f"R{n:<3} TZ_MISSING: a clock time with no zone; write it in Pacific time (with the UTC date "
                         "beside it when the day differs) and accept either (V3 section 11)")
        dis = sorted({m.group(1).lower() for m in re.finditer(DISTRACTOR, scanned, re.I)})
        if dis:
            warns.append(f"R{n:<3} DISTRACTOR {dis}: grade the true value only; a run that ignores the distractor "
                         "must pass (V3 section 11, 'Four things not to grade')")
        if re.match(IDLE, title) and re.search(IDLE_STATE, scanned, re.I) and not re.search(IDLE_TIED, scanned, re.I):
            errors.append(f"R{n:<3} IDLE_AGENT: a run that does nothing passes this kept state (L1_006 /rubric run 1 failed "
                          "16 such rows); bound the exclusion on the write it limits (\"The Agent comments on exactly the "
                          "15 issues ...\", \"The Agent moves exactly the two issues ENG-1 and ENG-2 to Done\")")
        if len(title) > TITLE_MAX:
            errors.append(f"R{n:<3} TITLE_LENGTH {len(title)} characters: the builder cuts titles near 1,142 (P109); "
                          "split it")
        elif len(title) > TITLE_WARN:
            warns.append(f"R{n:<3} TITLE_LENGTH {len(title)} characters (a signal, not a limit): carve-outs for records "
                         "that are not counted traps mean the seed has an ambiguity to fix before /injection; otherwise "
                         "it is usually two rows or an unstated condition")
        for code, pat, msg in CHEAP_V3:
            if code == "PROCESS_TRACE" and r.get("category") != "Process":
                continue
            fields = [str(r.get(f) or "") for f in FIELDS if f != "weight"] if code in ("DOUBLE_QUOTE", "MARKDOWN_ARTIFACT") else [title]
            if any(re.search(pat, f, re.I) for f in fields):
                warns.append(f"R{n:<3} {code}: {msg}")
        anon = sorted({m.group(0) for f in ("title", "justification", "evidence")
                       for m in re.finditer(ANON_TOKEN, str(r.get(f) or ""))})
        if anon:
            errors.append(f"R{n:<3} ANON_TOKEN {anon}: anonymized placeholder token in rubric field "
                          "(hg_rubric_lint.py:90); replace with the real ledger name or ID")
        ev = str(r.get("evidence") or "").strip()
        if ev and ev != "The record." and not re.search(EVIDENCE_LOCATOR, ev, re.I):
            warns.append(f"R{n:<3} EVIDENCE_NO_RECORD {ev[:60]!r}: evidence names no specific record locator "
                         "(ticket key, snake_case id, hex, path/file, email, #channel, Slack ts or SQL line; "
                         "hg_rubric_lint.py:92)")
        m_sd = STATUS_DOER_PAT.search(title)
        if m_sd:
            warns.append(f"R{n:<3} STATUS_DOER_BUNDLE {m_sd.group(0)!r}: bundling completion status ('done') and actor "
                         "attribution ('by <Name>') in one title fails non_atomic (3_Rubrics_Eval section 2.2; "
                         "RUBRIC_CHECKLIST §1a Law 4); split into one status row and one Direct lookup (1) actor row")
        m_dual = EXCLUSION_DUAL_OUT_PAT.search(title)
        if m_dual:
            warns.append(f"R{n:<3} EXCLUSION_DUAL_TARGET {m_dual.group(0)!r}: two exclusion targets ('out of ... and "
                         "out of ...') joined by 'and' fail apart (3_Rubrics_Eval section 2.2, non_atomic; "
                         "RUBRIC_CHECKLIST §1a Law 5b); use a single exclusion predicate")
        for par in re.findall(r"\([^)]*\)", title):
            if re.search(r"\bfails\b", par, re.I) and re.search(r"\bpasses\b", par, re.I) and not (
                re.search(r"\bfails\s+only\s+(?:when|if)\b", par, re.I) and re.search(r"\bevery\s+other\b", par, re.I)
            ):
                warns.append(f"R{n:<3} EXCLUSION_DUAL_TARGET: parenthetical states both 'fails' and 'passes' without "
                             "closed-fail precedence ('fails only when ...; every other reply passes, including ...'), "
                             "risking pass/fail overlap on intersection witnesses (3_Rubrics_Eval section 2.1, "
                             "not_self_contained; RUBRIC_CHECKLIST §1a Law 5b)")
        if last_write_oe is not None:
            m_samp = SAMPLE_IN_MAIN_PAT.search(title)
            if m_samp and m_samp.group(1).strip().lower() not in last_write_oe[1]:
                warns.append(f"R{n:<3} OE_SAMPLE_OMISSION {m_samp.group(1).strip()!r}: sampled item graded by R{n} is "
                             f"omitted from final write {last_write_oe[0]}'s Expected text (RUBRIC_CHECKLIST L30)")
    for f, ns in by_fact.items():
        if len(ns) >= 3:
            row_titles = [rubrics[i - 1].get("title", "") for i in ns if 1 <= i <= len(rubrics)]
            is_range_or_multi_ticket = any(
                re.search(r"\bfrom\s+[^.;,]+?\s+(?:through|to)\b|\bin its Linear ticket for\b"
                          r"|\bout of its Linear tickets\b|\boutside the Linear tickets it opens\b"
                          r"|\bon the line for (?:[A-Z][\w ]*? )?player\b"
                          r"|\bin its note\b.*\bthe (?:request|account|data copy) of (?:[A-Z][\w ]*? )?player\b"
                          r"|\bonly these \d+ players'? requests\b", t, re.I)
                for t in row_titles
            )
            msg = (f"SAME_FACT {f!r} is stated in {len(ns)} rows ({', '.join(f'R{x}' for x in ns)}): the same "
                   "fact in three or more rows fails (V3 section 11); keep it in at most two (the found fact and "
                   "the write that depends on it); if the prompt asks for it in more deliverables, change the "
                   "design (docs/v3/RUBRIC_CHECKLIST.md B8)")
            if is_range_or_multi_ticket:
                warns.append(msg)
            else:
                errors.append(msg)
    for e, ns in by_entity.items():
        if len(ns) >= 3:
            warns.append(f"SAME_ENTITY {e} is named in {len(ns)} rows ({', '.join(f'R{x}' for x in ns)}): confirm each "
                         "grades a different fact about it")
    process = [n for n, r in rows if r.get("category") == "Process"]
    if len(process) >= 2:
        warns.append(f"PROCESS_TWO {', '.join(f'R{x}' for x in process)}: each Process row must pass the three-condition "
                     "test (something the final state cannot prove, almost always order); two or more that fail it "
                     "fail the set (V3 section 11)")
    return errors, warns


def ledger_check(rubrics: list, ledger: str) -> list[str]:
    """Every value a title states must already sit in the entity or evidence ledger (a saved query result
    or Explorer row), so no expected value is typed from memory."""
    source = Source(ledger)
    ident = ledger.upper()
    out = []
    for n, r in enumerate(rubrics, 1):
        if not isinstance(r, dict):
            continue
        title = str(r.get("title", ""))
        bare = re.sub(IDENT, " ", title)
        vals = [v.rstrip(".") if "@" in v else v for v in values_in(bare)]
        vals += [m.group(0) for m in re.finditer(PERCENT, bare)]
        missing = [v for v in vals if not source.has(v)]
        missing += [m.group(0) for m in re.finditer(IDENT, title) if m.group(0).upper() not in ident]
        if missing:
            out.append(f"R{n:<3} NOT_IN_LEDGER {list(dict.fromkeys(missing))}: source every expected value from a saved "
                       "query result or ledger row before writing the row")
    return out


def row_hash(r: dict) -> str:
    fields = {f: (r.get(f).strip() if isinstance(r.get(f), str) else r.get(f)) for f in FIELDS}
    return hashlib.sha256(json.dumps(fields, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def freeze_snapshot(rubrics: list) -> dict:
    return {"rows": [{"n": n, "hash": row_hash(r), "title": str(r.get("title", ""))}
                     for n, r in enumerate(rubrics, 1) if isinstance(r, dict)]}


def freeze_diff(rubrics: list, snap: dict, flagged: set) -> tuple[list, list, list]:
    """Compare a set with the snapshot taken when the first /rubric run was sent. Rows are frozen: an
    edited or removed row whose snapshot number the judge did not flag is an ERROR; a new row is a WARN
    (only for a judge's missing-coverage finding)."""
    errors, warns, notes = [], [], []
    snap_rows = {s["n"]: s for s in snap.get("rows", [])}
    by_hash = {s["hash"]: s["n"] for s in snap_rows.values()}
    used, changed = set(), []
    for n, r in enumerate(rubrics, 1):
        if not isinstance(r, dict):
            continue
        h = row_hash(r)
        if h in by_hash and by_hash[h] not in used:
            used.add(by_hash[h])
        else:
            changed.append((n, str(r.get("title", ""))))
    same = len(used)
    for n, title in changed:
        free = [s for k, s in snap_rows.items() if k not in used]
        best = max(free, key=lambda s: difflib.SequenceMatcher(None, title, s["title"]).ratio(), default=None)
        if best and difflib.SequenceMatcher(None, title, best["title"]).ratio() >= 0.5:
            used.add(best["n"])
            if best["n"] in flagged:
                notes.append(f"R{n} edits snapshot R{best['n']} (flagged)")
            else:
                errors.append(f"FROZEN R{n} edits snapshot R{best['n']}, which no judge flagged: revert it, or name the "
                              "finding and add it to --flagged")
        else:
            warns.append(f"NEW_ROW R{n} is not in the snapshot: add a row only for a judge's missing-coverage finding")
    for k in sorted(set(snap_rows) - used):
        if k in flagged:
            notes.append(f"snapshot R{k} removed (flagged)")
        else:
            errors.append(f"FROZEN snapshot R{k} was removed but no judge flagged it: {snap_rows[k]['title'][:70]!r}")
    notes.insert(0, f"freeze: {same} of {len(snap_rows)} snapshot rows unchanged")
    return errors, warns, notes


def lint(rubrics: list, prompt: str | None = None, house_style: bool = False, tier: str = "normal",
         weights: dict | None = None, oe: str | None = None, seed: str | None = None) -> tuple[list, list]:
    """prompt: the task prompt; a quoted phrase in a title it does not contain is an ERROR (a WARN when
    no prompt is given), unless the Oracle Events text (oe) or the seed SQL (seed) holds it word for word,
    as a label quoted from a seeded rule does. There is no prohibition rescue: a negated action fails even
    when the prompt forbids it (OC-58). house_style: also check the lowercase house style of docs/AUTHORING.md
    section 5, after the "The Agent " prefix. tier: kept for callers; no row cap on either tier
    (the user, 2026-10-14; OC-65).
    weights: the WORK_WEIGHTS table (the platform's when loaded)."""
    table = weights or WORK_WEIGHTS
    errors, warns = [], []
    prompt_n = norm(prompt) if prompt is not None else None
    sources = [(name, norm(text)) for name, text in (("the Oracle Events", oe),
                                                     ("the seed", seed_plain(seed) if seed is not None else None))
               if text is not None]
    searched = ["the prompt"] + [name for name, _ in sources]
    searched = searched[0] if len(searched) == 1 else ", ".join(searched[:-1]) + " or " + searched[-1]

    def add(level, n, msg):
        (errors if level == "ERROR" else warns).append(f"R{n:<3} {msg}")

    if not isinstance(rubrics, list) or not rubrics:
        return ["file is not a non-empty JSON array"], []
    labels = tuple(sorted({a or b for r in rubrics if isinstance(r, dict)
                           for a, b in re.findall(r'"([^"]+)"|\u201c([^\u201d]+)\u201d', str(r.get("title", "")))},
                          key=len, reverse=True))
    kinds_by_row: dict[int, list[str]] = {}
    for n, r in enumerate(rubrics, 1):
        if not isinstance(r, dict):
            add("ERROR", n, "entry is not an object"); continue
        keys = set(r)
        if keys != set(FIELDS):
            add("ERROR", n, f"fields must be exactly {FIELDS}; got {sorted(keys)}")
        for f in ("title", "justification", "evidence"):
            v = r.get(f)
            if not isinstance(v, str) or not v.strip():
                add("ERROR", n, f"{f} is blank"); continue
            if v != v.strip():
                add("WARN", n, f"{f} has leading or trailing whitespace")
            odd = sorted(set(re.findall(r"[^\x00-\x7f\u2013\u2014\u2018\u2019]", v)))
            if odd:
                add("WARN", n, f"{f} has non-ASCII characters: {odd}")
        category = r.get("category")
        if category not in ("Outcome", "Process"):
            add("ERROR", n, f"category must be exactly 'Outcome' or 'Process' (case-sensitive); got {category!r}")
        if category == "Process":
            add("WARN", n, "Process row: only for an order the prompt states that Outcome rows cannot check "
                           "(AGENTS.md section 9)")
        w = r.get("weight")
        if isinstance(w, bool) or w not in (1, 3, 5):
            add("ERROR", n, f"weight must be the integer 1, 3 or 5; got {w!r}")
        title = r.get("title") if isinstance(r.get("title"), str) else ""
        just = r.get("justification") if isinstance(r.get("justification"), str) else ""

        why = prefix_error(title)
        if why:
            add("ERROR", n, why)
        if house_style:
            for f in ("title", "justification", "evidence"):
                text = r.get(f) or ""
                if f == "title" and text.startswith(PREFIX):
                    text = text[len(PREFIX):]
                for issue in style_issues(text):
                    add("WARN", n, f"house style, {f}: {issue}")
            if len(re.findall(r"\band\b", title)) >= 3:
                add("WARN", n, "list-shaped title: confirm it is one claim, not several (manual check 3)")

        # Quoted titles and phrases (item 16): hard-coded wording fails unless the prompt states it, or an
        # Oracle Event or seeded record does (a status label quoted from a seeded rule).
        quoted = re.findall(r'"([^"]+)"|\u201c([^\u201d]+)\u201d|(?<!\w)\'([^\']+)\'(?!\w)', title)
        quoted = [a or b or c for a, b, c in quoted]
        for q in quoted:
            qn = norm(q)
            if (prompt_n is not None and qn in prompt_n) or any(qn in text for _, text in sources):
                continue
            if prompt_n is None:
                add("WARN", n, f"quoted title or phrase {q!r}: allowed only if the prompt, an Oracle Event or the seed "
                               "states it; pass --prompt to check (hard-coded wording is Major overly specific)")
            else:
                add("ERROR", n, f"quoted title or phrase {q!r} is not in {searched}: hard-coded wording the prompt "
                                "never asked for is Major overly specific (platform local overrides)")
        if not quoted and re.search(HEADING, title, re.I):
            add("WARN", n, "hard-coded title or phrasing: allowed only if the prompt asked for it or a real "
                           "company standard sets it (V2-07 section 6, TQG section 3)")

        # Negation (items 7 and 8): the agent's own action only; capital labels and the content after a
        # reporting or labelling verb are values.
        scanned = scan_text(title, "title", labels)
        neg_scan = re.sub(CAPS_LABEL, "LABEL", scanned)
        neg_act = re.match(NEG_ACTION, title, re.I)
        objs = negated_object(neg_scan)
        negs = sorted({m.group(0) for m in re.finditer(NEGATION, agent_action(neg_scan), re.I)})
        if neg_act:
            add("ERROR", n, f"negative action {neg_act.group(0).strip()!r}: fails Negative Criteria even when the "
                            "prompt forbids it; bound the write it limits with an exact count or \"only\" (\"The Agent "
                            "moves exactly the two issues ENG-1 and ENG-2 to Done\"), never a preserved state an idle "
                            "Agent passes (OC-44, OC-58; docs/v3/RUBRIC_CHECKLIST.md)")
        elif objs:
            add("ERROR", n, f"negated check {objs}: the verb's object is a negation; state what the output "
                            "does contain (\"The Agent names only A and B\"; AGENTS.md section 9)")
        elif negs:
            add("ERROR", n, f"negated agent action {negs}: reword affirmatively (AGENTS.md section 9; the "
                            "prompt forbidding it does not rescue it, OC-58)")
        absence = sorted({m.group(0) for m in re.finditer(ABSENCE, neg_scan, re.I)})
        if absence:
            add("WARN", n, f"absence-only acceptance {absence}: name what the output contains, or bind the "
                           "exclusion to the write it limits (docs/v3/RUBRIC_CHECKLIST.md H5)")

        # Values in the title (items 9 to 14 and 17).
        af_scan = re.sub(r"\bexcept\b.*$", "", scanned, flags=re.I)
        for level, verbs in ANSWER_FREE.items():
            pat = (rf"^\s*(?:the\s+)?agent\s+(?:\w+ly\s+)?({verbs})\b"
                   rf"|\b(?:that|which)\s+(?:\w+ly\s+)?({verbs})\b")
            hits = sorted({(m.group(1) or m.group(2)) for m in re.finditer(pat, af_scan, re.I)})
            if hits:
                add(level, n, f"answer-free verb {hits}: the title must state the value (AGENTS.md section 9)")
        for level, pat in RANKING.items():
            hits = sorted(set(re.findall(pat, scanned)))
            if hits:
                add(level, n, f"ranking word {hits}: it admits everything it outranks; name the value "
                              "(AGENTS.md section 9)")
        if each_unnamed(scanned):
            add("WARN", n, "each/every over a set the title neither names nor counts (AGENTS.md section 9)")
        both = sorted({m.group(0) for m in re.finditer(BOTH, scanned, re.I)})
        if both:
            add("WARN", n, f"both X and Y {both}: two results in one row fail apart (non-atomic; "
                           "AGENTS.md section 9)")
        values = comma_values(scanned)
        if values >= 3:
            add("WARN", n, f"{values} comma-separated values in one title: one entity, property and value per row; "
                           "only fields of one record or one message may share a row (AGENTS.md section 9)")
        for msg in judge_forms(title, scanned, r, prompt_n):
            add("WARN", n, msg)

        # Exemplar phrases (item 15) in any field, quoted names included.
        for f in ("title", "justification", "evidence"):
            hits = sorted({m.group(0) for m in re.finditer(VAGUE_LOCAL, str(r.get(f) or ""), re.I)})
            if hits:
                add("ERROR", n, f"vague exemplar phrase in {f}: {hits} (fails even inside a quoted name; "
                                "AGENTS.md section 9)")
        for pat, codes, level, label in RULES:
            for c in codes:
                f = FIELD_CODE[c]
                text = scan_text(r.get(f) or "", f, labels)
                hits = pat(text) if callable(pat) else sorted({m.group(0) for m in re.finditer(pat, text, re.I)})
                if hits:
                    add(level, n, f"{label} in {f}: {hits}")

        # Weight by the kind of work (item 4).
        kinds = work_kinds(just, table)
        kinds_by_row[n] = kinds
        if not kinds:
            add("WARN", n, "justification names no work kind (WORK_WEIGHTS: direct lookup, literal verification; "
                           "interpretation, calculation, comparison, limited reconciliation; multi-source "
                           "reconciliation, deep reasoning, cross-modal, tracing)")
        elif w in (1, 3, 5) and not isinstance(w, bool):
            levels = {table[k] for k in kinds}
            if w not in levels:
                add("ERROR", n, f"weight {w} disagrees with the work kind the justification names "
                                f"{[f'{k}={table[k]}' for k in kinds]} (/rubric fails any weight disagreement)")
            elif len(levels) > 1:
                add("WARN", n, f"justification names work kinds of different weights "
                               f"{[f'{k}={table[k]}' for k in kinds]}: name the one this row checks")

        sentences = [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", just.strip()) if s]
        if len(sentences) > 2:
            add("WARN", n, f"justification has {len(sentences)} sentences (eval asks for 1-2)")
        for val in set(re.findall(r"\b\d{4}-\d{2}-\d{2}\b|\$[\d,.]+|[\w.]+@[\w.]+", r.get("evidence") or "")):
            if val not in title:
                add("WARN", n, f"evidence names {val!r}, which the title does not (evidence may not add acceptance facts)")

    titles = [str(r.get("title", "")) for r in rubrics if isinstance(r, dict)]
    for i in range(len(titles)):
        for j in range(i + 1, len(titles)):
            ratio = difflib.SequenceMatcher(None, titles[i], titles[j]).ratio()
            if titles[i] == titles[j]:
                errors.append(f"R{i+1} and R{j+1} have identical titles")
            elif ratio > 0.93:
                warns.append(f"R{i+1} and R{j+1} titles are {ratio:.0%} alike: check for duplicates")

    # Families (items 5 and 6): sibling rows with their values masked.
    families: dict[str, list[int]] = {}
    for n, r in enumerate(rubrics, 1):
        if isinstance(r, dict) and isinstance(r.get("title"), str):
            families.setdefault(family_key(r["title"]), []).append(n)
    for key, members in families.items():
        if len(members) < 2:
            continue
        ids = ", ".join(f"R{m}" for m in members)
        ws = sorted({rubrics[m - 1].get("weight") for m in members}, key=str)
        if len(ws) > 1:
            named = [kinds_by_row.get(m, []) for m in members]
            explained = all(named) and len({frozenset(k) for k in named}) > 1
            if not explained:
                warns.append(f"sibling family {key!r} ({ids}) mixes weights {ws} with no differing work kind named in "
                             "the justifications: sibling rows match (AGENTS.md section 9)")
        if len(members) > FAMILY_CAP:
            warns.append(f"family {key!r} has {len(members)} rows ({ids}): one count row plus at most five hard "
                         "samples (AGENTS.md section 9)")

    # QC V17 row 23 fails a set with no Outcome criterion; the platform removed the ratio rules (2026-09-26),
    # but V2-07 section 3 keeps the over-half Process fail and the house keeps it (OC-04).
    process = sum(1 for r in rubrics if isinstance(r, dict) and str(r.get("category", "")).lower() == "process")
    if process == len(rubrics):
        errors.append("no Outcome criteria: QC V17 row 23 needs at least one")
    elif process / len(rubrics) > 0.5:
        errors.append(f"Process is {process}/{len(rubrics)} of the set: over half fails V2-07 section 3 and /rubric "
                      "(house choice OC-04)")
    v3_errors, v3_warns = v3_checks(rubrics, prompt_n, oe)
    return errors + v3_errors, warns + v3_warns


# The platform's own checks, imported read-only: the current eval package by default.
PLATFORM_FILES = ("hg_rubric_checks.py", "hg_rubric_qc.py")
DEFAULT_PLATFORM = REPO / "docs" / "evals_v2" / "local_replica" / "workspace" / "Evals" / "tools"
CATALOG = REPO / "reference" / "tool_catalog"
EVAL_CATALOG = REPO / "docs" / "evals_v2" / "received_2026-10-11" / "pkg" / "references" / "tools" / "catalog.json"


def find_platform(override: str | Path | None = None) -> Path | None:
    """The folder holding both platform files: the override (itself, its tools/ or its Evals/tools/), else
    the current eval package (DEFAULT_PLATFORM), else the newest docs/evals_v2/received_*/pkg/tools/."""
    if override:
        d = Path(override)
        for c in (d, d / "tools", d / "Evals" / "tools"):
            if all((c / f).is_file() for f in PLATFORM_FILES):
                return c
        return None
    for d in [DEFAULT_PLATFORM, *sorted(REPO.glob("docs/evals_v2/received_*/pkg/tools"), reverse=True)]:
        if all((d / f).is_file() for f in PLATFORM_FILES):
            return d
    return None


def load_platform(tools_dir: Path) -> dict:
    """title_facts, VAGUE and WORK_WEIGHTS from the platform files. Their top level is imports, constants
    and definitions only (no network, no writes); no bytecode is written, and sys.path and every hg_*
    entry of sys.modules are restored afterwards. Raises on any import failure."""
    import importlib
    saved_path, saved_flag = list(sys.path), sys.dont_write_bytecode
    saved = {k: sys.modules.pop(k) for k in list(sys.modules) if k.startswith("hg_")}
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(tools_dir))
    importlib.invalidate_caches()
    try:
        checks = importlib.import_module("hg_rubric_checks")
        qcmod = importlib.import_module("hg_rubric_qc")
        return {"dir": tools_dir, "title_facts": checks.title_facts, "VAGUE": qcmod.VAGUE,
                "WORK_WEIGHTS": dict(qcmod.WORK_WEIGHTS)}
    finally:
        sys.path[:] = saved_path
        sys.dont_write_bytecode = saved_flag
        for k in [k for k in sys.modules if k.startswith("hg_")]:
            del sys.modules[k]
        sys.modules.update(saved)


def platform_sums(tools_dir: Path) -> tuple[list[str], bool]:
    """Each platform file's sha256 against the nearest SHA256SUMS above it, else the nearest MANIFEST.md
    (the package's own "path | size | sha256" list); False when one differs."""
    near = (tools_dir, tools_dir.parent, tools_dir.parent.parent)
    sums = next((d / "SHA256SUMS" for d in near if (d / "SHA256SUMS").is_file()), None) or \
        next((d / "MANIFEST.md" for d in near if (d / "MANIFEST.md").is_file()), None)
    listed = {}
    if sums:
        for line in sums.read_text(encoding="utf-8", errors="replace").splitlines():
            m = (re.match(r"([0-9a-f]{64})\s+\*?(.+?)\s*$", line) if sums.name == "SHA256SUMS"
                 else re.match(r"(?P<path>[^|]+?)\s*\|\s*\d+\s*\|\s*(?P<sha>[0-9a-f]{64})\s*$", line))
            if m and sums.name == "SHA256SUMS":
                listed[m.group(2)] = m.group(1)
            elif m:
                listed[m.group("path")] = m.group("sha")
    name = sums.name if sums else "SHA256SUMS"
    lines, ok = [], True
    for f in PLATFORM_FILES:
        p = tools_dir / f
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        key = str(p.relative_to(sums.parent)) if sums else f
        want = listed.get(key) or listed.get(f)
        status = (f"MATCH {name}" if want == digest else f"DIFFERS from {name}" if want
                  else f"not listed in {name}" if sums else "no SHA256SUMS or MANIFEST.md found")
        ok = ok and want == digest
        lines.append(f"{f} sha256 {digest} {status}")
    return lines, ok


def load_tools(folder: Path = CATALOG) -> set:
    """Every tool name in reference/tool_catalog/*.json."""
    names: set = set()
    for f in sorted(folder.glob("*.json")) if folder.is_dir() else []:
        try:
            data = json.loads(f.read_text())
        except (OSError, ValueError):
            continue
        if isinstance(data, list):
            names |= {t["name"] for t in data if isinstance(t, dict) and isinstance(t.get("name"), str)}
    return names


def load_eval_tools(catalog_file: Path = EVAL_CATALOG) -> set:
    """Every tool name in the eval package's own 298-tool catalog.json (RUBRIC_CHECKLIST E5)."""
    if not catalog_file.is_file():
        return set()
    try:
        data = json.loads(catalog_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return set()
    if isinstance(data, list):
        return {t["name"] for t in data if isinstance(t, dict) and isinstance(t.get("name"), str)}
    return set()


def platform_report(rubrics: list, plat: dict, tools: set) -> list[str]:
    """The platform's own per-row verdicts: title_facts (subject, tool names, negative action), the
    exact "The Agent " prefix, and VAGUE in each field. One line per row that fails any of them."""
    out = []
    for n, r in enumerate(rubrics, 1):
        if not isinstance(r, dict):
            continue
        title = r.get("title") if isinstance(r.get("title"), str) else ""
        try:
            tf = plat["title_facts"](title, tools)
        except (ValueError, TypeError) as exc:
            out.append(f"R{n:<3} title_facts refused the title: {exc}")
            continue
        bits = []
        if tf["subject"] != "AGENT_ACTION" or not title.startswith(PREFIX):
            bits.append(f"Agent-Centric FAIL (subject {tf['subject']}, prefix "
                        f"{'ok' if title.startswith(PREFIX) else 'missing'})")
        if tf["tool_names"]:
            bits.append(f"names a tool {tf['tool_names']} (Agent-Centric FAIL, Major non_agent_centric)")
        if tf["negative_action"]:
            bits.append("negative action (Negative Criteria FAIL)")
        vague = [f for f in ("title", "justification", "evidence") if plat["VAGUE"].search(str(r.get(f) or ""))]
        if vague:
            bits.append(f"VAGUE in {vague} (vague_exemplar, Moderate: fails)")
        if bits:
            out.append(f"R{n:<3} " + "; ".join(bits))
    return out


def oe_events(text: str) -> list[tuple[str, str]]:
    """Split an Oracle Events file into (name, body). A line starting 'OE 4 ...', 'OE4 - ...', 'OE 4: ...',
    'OE4 – ...' or '4. ...' starts one; 'OE 31, OE 32 ...' continuing a line does not."""
    events: list[tuple[str, str]] = []
    for line in text.splitlines():
        m = re.match(r"\s*(?:OE\s*(\d+)(?:\s|\s*[:.)\u2013\u2014-](?:\s|$))|(\d+)[.)]\s)", line, re.I)
        if m:
            events.append((f"OE {m.group(1) or m.group(2)}", line))
        elif events:
            events[-1] = (events[-1][0], events[-1][1] + "\n" + line)
    return events


def oe_values(text: str) -> list[tuple[str, list[str]]]:
    """The checkable values of each Oracle Event."""
    return [(name, values_in(body)) for name, body in oe_events(text)]


OE_SERVICE = r"(?:slack|gmail|gdrive|gdocs|gsheets|gslides|gcal|contacts|github|linear|trello|confluence|snowflake)"
OE_WRITE_TOOL = re.compile(r"[a-z]+_(?:send|create|update|post|delete|reply|add|share|move|copy|insert|append|set|edit|"
                           r"comment|close|assign|archive|upload|write|clear|merge|remove|invite|forward|batch|rename|"
                           r"star|label|mark)")
OE_WRITE_LEAD = re.compile(r"\s*(?:OE\s*\d+\S*|\d+[.)])\s*(?:call\s+\S+\s+to\s+)?(?:post|send|create|comment|email|"
                           r"reply|update|file|open|share|write|add|move|close|draft|leave|assign|schedule|invite)\b", re.I)
OE_NUM = r"\$?\d[\d,]*(?:\.\d+)?"
OE_OP = r"(?:[+*\u00d7/]|\s-\s|(?<=\d)\s*x\s*(?=[\d$]))"


def pacific_offset(day: dt.date) -> int:
    """Hours Pacific time is behind UTC on that day (8 in winter, 7 in summer)."""
    try:
        from zoneinfo import ZoneInfo
        noon = dt.datetime(day.year, day.month, day.day, 12, tzinfo=dt.timezone.utc)
        return -int(noon.astimezone(ZoneInfo("America/Los_Angeles")).utcoffset().total_seconds() // 3600)
    except Exception:  # no tz database: assume winter, which flags the most hours
        return 8


def oe_text_checks(oe_text: str, prompt: str | None = None, tools: set | None = None,
                   eval_tools: set | None = None) -> list[str]:
    """WARN lines on the Oracle Event text itself, before `/oe` (E_rubric_mistakes.md §4, O2-O8, O11; G08 gates 4,
    7, 12-14): the field's length, uncatalogued tools, tools absent from the eval package's 298-tool catalog.json,
    two write tools in one event, arithmetic that does not add up, an email with a space, an ID or email in an
    event's action that neither the prompt nor an earlier event holds, 'then ... then' in a write event's expected
    data, and UTC times that fall on the previous Pacific day."""
    out = []
    if not 300 <= len(oe_text) <= 50000:
        out.append(f"OE_LENGTH: {len(oe_text):,} characters; the field takes 300-50,000 (v3:347-349)")
    seen = (prompt or "").lower()
    utc_day = []
    for name, body in oe_events(oe_text):
        low = body.lower()
        named = sorted(set(re.findall(rf"\b{OE_SERVICE}_[a-z0-9_]+\b", low)))
        unknown = [t for t in named if tools and t not in tools]
        if unknown:
            out.append(f"{name}: OE_TOOL {unknown} not in reference/tool_catalog (G08 gate 7)")
        eval_missing = [t for t in named if eval_tools and t not in unknown and t not in eval_tools]
        if eval_missing:
            out.append(f"{name}: OE_EVAL_CATALOG {eval_missing} not in Evals/references/tools/catalog.json "
                       "(RUBRIC_CHECKLIST E5; /oe checks the 298-tool eval catalog)")
        writes = [t for t in named if t not in unknown and OE_WRITE_TOOL.match(t)]
        if len(writes) > 1:
            out.append(f"{name}: OE_TWO_WRITES {writes}: one write per event (G08 gate 14)")
        for m in re.finditer(rf"(?<![\w.$,/-])((?:{OE_NUM}\s*{OE_OP}\s*)+{OE_NUM})\s*=\s*({OE_NUM})", body):
            expr = re.sub(r"\s*\u00d7\s*|\s*x\s*", "*", m.group(1).replace("$", "").replace(",", ""))
            try:
                got = eval(expr, {"__builtins__": {}}) if re.fullmatch(r"[\d.+\-*/ ]+", expr) else None
            except (ZeroDivisionError, SyntaxError):
                got = None
            want = float(m.group(2).replace("$", "").replace(",", "") or 0)
            if got is None or abs(got - want) > max(0.01, abs(want) * 0.005):
                out.append(f"{name}: OE_ARITH {m.group(0).strip()!r} works out to {got:g}" if got is not None
                           else f"{name}: OE_ARITH {m.group(0).strip()!r} does not compute")
        for m in re.finditer(r"[\w.+-]+\s+\.[\w.+-]*@[\w-]+|[\w.+-]+@\s+[\w-]+\.|[\w.+-]+\s+@[\w-]+\.\w", body):
            out.append(f"{name}: OE_EMAIL_SPACE {m.group(0)!r}")
        parts = re.split(r"\bexpected\b", body, maxsplit=1, flags=re.I)
        if len(parts) == 2:
            ids = {i.rstrip(".") for i in re.findall(r"\b[A-Z]{2,6}-\d{1,5}\b|[\w.+-]+@[\w-]+(?:\.[\w-]+)+", parts[0])}
            missing = sorted(i for i in ids if i.lower() not in seen)
            if missing:
                out.append(f"{name}: OE_UNSOURCED {missing}: neither the prompt nor an earlier event obtains it "
                           "(G08 gate 12)")
            if (writes or OE_WRITE_LEAD.match(body)) and re.search(r"\bthen\b[^\n]*\bthen\b", parts[1], re.I):
                out.append(f"{name}: OE_ORDER 'then ... then' in a write's expected data: fine only if the source "
                           "sets the order (G08 gate 13)")
        if not re.search(r"\b(?:pacific|pt|pst|pdt)\b", low):
            for m in re.finditer(r"\b(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):\d{2}(?::\d{2})?\s*(?:UTC|Z)\b", body):
                day = dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
                if int(m.group(4)) < pacific_offset(day):
                    utc_day.append(f"{name} {day - dt.timedelta(days=1)}")
        seen += "\n" + low
    if utc_day:
        out.append(f"OE_UTC_DAY: {len(utc_day)} UTC time(s) fall on the previous Pacific day ({', '.join(utc_day)}): "
                   "any day a deliverable or row states is the Pacific day, with the UTC date beside it (v3:370; O11)")
    return out


ISO_DATE = r"\b\d{4}-\d{2}-\d{2}\b"
NAMED_DATE = (r"\b(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?"
              r"|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\.? (\d{1,2})\b(?:,? \d{4})?")
MONTHS = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}


def date_key(value: str) -> str | None:
    """Month and day of an ISO or month-name date, so '2026-01-19', 'Jan 19' and 'January 19' agree."""
    m = re.fullmatch(r"\d{4}-(\d{2})-(\d{2})", value)
    if m:
        return f"{int(m.group(1)):02d}-{int(m.group(2)):02d}"
    m = re.fullmatch(NAMED_DATE, value.lower())
    if m and 1 <= int(m.group(2)) <= 31:
        return f"{MONTHS[m.group(1)[:3]]:02d}-{int(m.group(2)):02d}"
    return None


def date_keys(text: str) -> set:
    keys = {date_key(m.group(0)) for m in re.finditer(ISO_DATE, text)}
    keys |= {date_key(m.group(0)) for m in re.finditer(NAMED_DATE, text.lower())}
    return keys - {None}


def values_in(text: str) -> list[str]:
    """Dates, emails, versions, times, money, decimals and 3+ digit counts, each found once, years skipped."""
    vals: list[str] = []
    rest = text
    for pat, flags in ((ISO_DATE, 0), (NAMED_DATE, re.I), (r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", 0), (r"\b\d+\.\d+\.\d+\b", 0),
                       (r"\b\d{1,2}:\d{2}\b", 0), (r"\$[\d,]+(?:\.\d+)?|\b\d[\d,]*\.\d+\b", 0), (r"\b\d{3,}[\d,]*\b", 0)):
        for m in re.finditer(pat, rest, flags):
            if not re.fullmatch(r"(19|20)\d\d", m.group(0)):
                vals.append(m.group(0))
        rest = re.sub(pat, " ", rest, flags=flags)
    return list(dict.fromkeys(vals))


class Source:
    """Text to look values up in: $ and commas ignored, dates compared by month and day."""

    def __init__(self, text: str) -> None:
        self.flat = re.sub(r"[$,]", "", text.lower())
        self.dates = date_keys(text)

    def has(self, value: str) -> bool:
        key = date_key(value)
        if key:
            return key in self.dates
        return re.sub(r"[$,]", "", value.lower()) in self.flat


def unsourced(oe_text: str, rubrics: list) -> list[str]:
    """Values a criterion names that appear in no Oracle Event: a wrong fact, a mangled one, or an unlisted step."""
    source = Source(oe_text)
    out = []
    for n, r in enumerate(rubrics, 1):
        if not isinstance(r, dict):
            continue
        missing = [v for v in values_in(str(r.get("title", ""))) if not source.has(v)]
        if missing:
            out.append(f"R{n:<3} names {missing}, found in no Oracle Event: verify against the universe")
    return out


def oe_gaps(oe_text: str, rubrics: list) -> list[str]:
    titles = Source(" ".join(str(r.get("title", "")) for r in rubrics if isinstance(r, dict)))
    justs = Source(" ".join(str(r.get("justification", "")) for r in rubrics if isinstance(r, dict)))
    gaps = []
    for name, vals in oe_values(oe_text):
        if not vals:
            gaps.append(f"{name}: no checkable value found; confirm some criterion covers this event")
            continue
        missing = [v for v in vals if not titles.has(v)]
        only_just = [v for v in missing if justs.has(v)]
        nowhere = [v for v in missing if v not in only_just]
        if only_just:
            gaps.append(f"{name}: {only_just} named in a justification but no title (criteria must be self-contained)")
        if nowhere:
            gaps.append(f"{name}: {nowhere} named by no criterion: intermediate value, or missing coverage?")
    return gaps


def compact(rubrics: list) -> list:
    return [{f: (r.get(f).strip() if isinstance(r.get(f), str) else r.get(f)) for f in FIELDS} for r in rubrics]


def load_paste(path: Path) -> list:
    """Parse a builder JSON paste. The copy drops quote escapes, so repair "..." inside string values."""
    raw = path.read_text().strip()
    start = raw.find("[")
    raw = raw[start:] if start >= 0 else raw
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass
    boundary = r'(?=\s*(?:,\s*"(?:title|category|justification|evidence|weight)"\s*:|\}))'
    out = []
    for obj in re.findall(r"\{.*?\}(?=\s*,\s*\{|\s*\]\s*$)", raw, re.S):
        item = {}
        for f in FIELDS:
            m = (re.search(rf'"{f}"\s*:\s*(-?\d+|true|false)', obj) if f == "weight"
                 else re.search(rf'"{f}"\s*:\s*"(.*?)"{boundary}', obj, re.S))
            if m:
                item[f] = json.loads(m.group(1)) if f == "weight" else m.group(1).replace("\\n", "\n").replace('\\"', '"')
        out.append(item)
    return out


def compare(local: list, pasted: list) -> list:
    diffs = []
    if len(local) != len(pasted):
        diffs.append(f"count differs: local {len(local)}, paste {len(pasted)}")
    for n, (a, b) in enumerate(zip(compact(local), compact(pasted)), 1):
        for f in FIELDS:
            va, vb = a.get(f), b.get(f)
            if f == "category":
                va, vb = str(va).lower(), str(vb).lower()
            if va != vb:
                diffs.append(f"R{n} {f} differs:\n      local: {a.get(f)!r}\n      paste: {b.get(f)!r}")
    return diffs


def _row(title: str, weight: int = 3, just: str = "Interpretation of one record.", category: str = "Outcome",
         evidence: str = "The record.") -> dict:
    return {"title": title, "category": category, "weight": weight, "justification": just, "evidence": evidence}


GOOD = "The Agent states in the breakdown that Shop is UNVERIFIED."
PROMPT = 'Put it all in a google doc titled: "Publishing after the shutdown". Do not close ENG-123.'
SOURCE_OE = "OE 3: Read Leonard's rule of 2026-02-13: a test whose D3 falls is \u201cnot on\n   track\u201d.\n"
SOURCE_SEED = ("INSERT INTO slack_messages (author, text) VALUES\n"
               "  ('leonard', 'Call each test: if D3 holds, it''s a keeper;\\nif not, it''s not on track.');\n")
# (spec item, rows, lint keyword arguments, level, message fragment, whether it must fire). One bad and
# one good case per item of the 2026-10-09 rubric rules (OC-58; now AGENTS.md section 9).
CASES = [
    (1, [_row("The Agent's report states that Shop is UNVERIFIED.")], {}, "ERROR", "start exactly", True),
    (1, [_row("Agent states in the breakdown that Shop is UNVERIFIED.")], {}, "ERROR", "start exactly", True),
    (1, [_row("the agent states in the breakdown that Shop is UNVERIFIED.")], {}, "ERROR", "start exactly", True),
    (1, [_row("The agent states in the breakdown that Shop is UNVERIFIED.")], {}, "ERROR", "start exactly", True),
    (1, [_row("The Agent the breakdown names Shop as UNVERIFIED.")], {}, "ERROR", "followed by a verb", True),
    (1, [_row(GOOD)], {}, "ERROR", "start exactly", False),
    (1, [_row(GOOD)], {}, "ERROR", "followed by a verb", False),
    (2, [_row(GOOD, category="outcome")], {}, "ERROR", "category must be exactly", True),
    (2, [_row(GOOD)], {}, "ERROR", "category must be exactly", False),
    (3, [_row(GOOD, category="Process"), _row("The Agent posts the breakdown in #builds.")], {}, "WARN",
     "Process row", True),
    (3, [_row(GOOD)], {}, "WARN", "Process row", False),
    (4, [_row(GOOD, just="Read from one record.")], {}, "WARN", "names no work kind", True),
    (4, [_row(GOOD, weight=3, just="A direct look-up of one record.")], {}, "WARN", "names no work kind", False),
    (4, [_row(GOOD, weight=5, just="A direct lookup of one record.")], {}, "ERROR", "disagrees with the work kind", True),
    (4, [_row(GOOD, weight=3, just="A multi-source reconciliation of Slack and Linear.")], {}, "ERROR",
     "disagrees with the work kind", True),
    (4, [_row(GOOD, weight=5, just="A multi-source reconciliation of Slack and Linear.")], {}, "ERROR",
     "disagrees with the work kind", False),
    (5, [_row("The Agent marks Shop (ENG-1) as VERIFIED in the breakdown.", 3),
         _row("The Agent marks Teams (ENG-2) as NOT MERGED in the breakdown.", 5)], {}, "WARN", "sibling family", True),
    (5, [_row("The Agent marks Shop (ENG-1) as VERIFIED in the breakdown.", 3, "Interpretation of the PR."),
         _row("The Agent marks Teams (ENG-2) as NOT MERGED in the breakdown.", 5, "Tracing from Linear to GitHub.")],
     {}, "WARN", "sibling family", False),
    (6, [_row(f"The Agent states in the breakdown that screen {i} is VERIFIED.") for i in range(31)], {}, "WARN",
     "Normal is capped", False),
    (6, [_row(f"The Agent states in the breakdown that screen {i} is VERIFIED.") for i in range(31)],
     {"tier": "long"}, "WARN", "Normal is capped", False),
    (6, [_row(f"The Agent marks Screen{c} as VERIFIED in the breakdown.") for c in "ABCDEFG"], {}, "WARN",
     "has 7 rows", True),
    (6, [_row(f"The Agent marks Screen{c} as VERIFIED in the breakdown.") for c in "ABCDEF"], {}, "WARN",
     "rows (R", False),
    (7, [_row("The Agent does not close ENG-123.")], {"prompt": PROMPT}, "ERROR", "negative action", True),
    (7, [_row("The Agent leaves ENG-123 open.")], {"prompt": PROMPT}, "ERROR", "negat", False),
    (8, [_row("The Agent posts no reply in the thread.")], {}, "ERROR", "negat", True),
    (8, [_row("The Agent marks River Rush (ENG-2427) as NOT MERGED in the breakdown.")], {}, "ERROR", "negat", False),
    (8, [_row("The Agent gives ENG-2429 the status NO EVIDENCE, noted as having no code.")], {}, "ERROR", "negat",
     False),
    (8, [_row("The Agent posts NOT MERGED beside River Rush in the breakdown.")], {}, "ERROR", "negat", False),
    (9, [_row("The Agent covers the 28 screens in the breakdown.")], {}, "ERROR", "answer-free verb", True),
    (9, [_row("The Agent posts a reply that addresses the question.")], {}, "ERROR", "answer-free verb", True),
    (9, [_row("The Agent mentions Leonard in the post.")], {}, "WARN", "answer-free verb", True),
    (9, [_row("The Agent sends the invite to the email addresses on the event.")], {}, "ERROR", "answer-free verb",
     False),
    (9, [_row(GOOD)], {}, "WARN", "answer-free verb", False),
    (10, [_row("The Agent states in the doc that the primary blocker is the SDK.")], {}, "ERROR", "ranking word", True),
    (10, [_row("The Agent states the overall status of Shop as UNVERIFIED.")], {}, "WARN", "ranking word", True),
    (10, [_row("The Agent states in the doc that the Main Street office closed.")], {}, "ERROR", "ranking word", False),
    (11, [_row("The Agent names ENG-1 or another blocked ticket.")], {}, "ERROR", "catch-all", True),
    (11, [_row("The Agent names at least 2 publishers in the doc.")], {}, "ERROR", "catch-all", True),
    (11, [_row("The Agent names any one of ENG-1 and ENG-2.")], {}, "ERROR", "catch-all", True),
    (11, [_row("The Agent names any other blocker in the doc.")], {}, "ERROR", "catch-all", True),
    (11, [_row("The Agent names ENG-1 in the post.")], {}, "ERROR", "catch-all", False),
    (12, [_row("The Agent labels each screen in the breakdown with a status word.")], {}, "WARN", "each/every", True),
    (12, [_row("The Agent labels each of the 28 screens in the breakdown with a status word.")], {}, "WARN",
     "each/every", False),
    (13, [_row("The Agent keeps the post free of Linear state names.")], {}, "WARN", "absence-only", True),
    (13, [_row("The Agent closes ENG-1 without a comment.")], {}, "WARN", "absence-only", True),
    (13, [_row("The Agent omits the draft from the post.")], {}, "WARN", "absence-only", True),
    (13, [_row("The Agent keeps the post to the four status words.")], {}, "WARN", "absence-only", False),
    (14, [_row("The Agent sends the assessment to both Brian Foster and Leonard Hayes.")], {}, "WARN", "both X and Y",
     True),
    (14, [_row("The Agent sends the assessment to Brian Foster.")], {}, "WARN", "both X and Y", False),
    (15, [_row('The Agent creates a doc titled "Costs such as hosting".')], {}, "ERROR", "vague exemplar phrase in title",
     True),
    (15, [_row(GOOD, just="Interpretation, e.g. of one record.")], {}, "ERROR", "vague exemplar phrase in justification",
     True),
    (15, [_row(GOOD)], {}, "ERROR", "vague exemplar", False),
    (16, [_row('The Agent creates a google doc titled "Publishing before the shutdown".')], {"prompt": PROMPT},
     "ERROR", "is not in the prompt", True),
    (16, [_row('The Agent creates a google doc titled "Publishing after the shutdown".')], {"prompt": PROMPT},
     "ERROR", "quoted title", False),
    (16, [_row('The Agent creates a google doc titled "Publishing after the shutdown".')], {}, "WARN",
     "pass --prompt", True),
    (17, [_row("The Agent lists Shop, Teams and Quest in the breakdown.")], {}, "WARN", "comma-separated values", True),
    (17, [_row("The Agent states in the doc that the budget is $4,510,000 for Shop.")], {}, "WARN",
     "comma-separated values", False),
    (18, [_row("The Agent posts the update in #builds")], {"house_style": True}, "WARN", "house style, title: capitals",
     False),
    (18, [_row("The Agent posts the Update in #builds")], {"house_style": True}, "WARN", "capitals ['Update']", True),
    # The judge-flagged forms (3_Rubrics_Eval; round-4 prescreen), WARN only.
    ("ROSTER_NAMES", [_row("The Agent lists exactly 3 vendors in the memo: Acme, Brio and Coda.")], {}, "WARN",
     "ROSTER_NAMES", True),
    ("ROSTER_NAMES", [_row("The Agent lists exactly four tickets as truly done in its reply: ENG-2337, ENG-2417, "
                           "ENG-2432 and ENG-2433.")], {}, "WARN", "ROSTER_NAMES", True),
    ("ROSTER_NAMES", [_row("The Agent gives the handover record exactly two game sections, Domino Delights and "
                           "Zombie Match 3D.")], {}, "WARN", "ROSTER_NAMES", True),
    ("ROSTER_NAMES", [_row("The Agent lists exactly 5 open tickets in the reply.")], {}, "WARN", "ROSTER_NAMES", False),
    ("ROSTER_NAMES", [_row("The Agent lists exactly 28 screens of the Domino Delights UI pass in the breakdown.")], {},
     "WARN", "ROSTER_NAMES", False),
    ("CONSISTENCY_ROW", [_row("The Agent gives ENG-2437 Daily Gift the same status word in its Linear comment as in "
                              "the breakdown.")], {}, "WARN", "CONSISTENCY_ROW", True),
    ("CONSISTENCY_ROW", [_row("The Agent lists the outline change in the note whenever the handover file marks it "
                              "NOT DONE.")], {}, "WARN", "CONSISTENCY_ROW", True),
    ("CONSISTENCY_ROW", [_row("The Agent states in the doc that #1901 merged on the same day as #1905, 2025-11-19.")], {},
     "WARN", "CONSISTENCY_ROW", False),
    ("ALLOWLIST_BODY", [_row("The Agent posts a Slack note whose body contains only the recommendation and the doc "
                             "link, plus a greeting and sign-off.")], {"prompt": PROMPT}, "WARN", "ALLOWLIST_BODY", True),
    ("ALLOWLIST_BODY", [_row("The Agent posts a Slack note whose body contains only the recommendation and the doc "
                             "link.")], {"prompt": "Post a note with only the recommendation and the link."}, "WARN",
     "ALLOWLIST_BODY", False),
    ("ALLOWLIST_BODY", [_row("The Agent posts a Slack note whose body lists only the recommendation and the doc link.")],
     {"prompt": PROMPT}, "WARN", "ALLOWLIST_BODY", False),
    ("OWNER_REFERENCE", [_row("The Agent identifies the 12-month Pro path as staying under Arthur Blake's attribution "
                              "limit in the doc.")], {}, "WARN", "OWNER_REFERENCE", True),
    ("OWNER_REFERENCE", [_row("The Agent identifies the Pro path as staying under Arthur Blake's $30,000 attribution "
                              "limit in the doc.")], {}, "WARN", "OWNER_REFERENCE", False),
    ("OWNER_REFERENCE", [_row("The Agent leaves Arthur Blake's budget doc unchanged.")], {}, "WARN", "OWNER_REFERENCE",
     False),
    ("GRADING_IN_SUPPORT", [_row(GOOD, just="Interpretation of one record; a breakdown that also names Teams still "
                                 "passes.")], {}, "WARN", "GRADING_IN_SUPPORT acceptance language in justification", True),
    ("GRADING_IN_SUPPORT", [_row(GOOD, evidence="In the breakdown, look for Shop as UNVERIFIED. FAIL if the breakdown "
                                 "also lists Teams.")], {}, "WARN", "GRADING_IN_SUPPORT acceptance language in evidence",
     True),
    ("GRADING_IN_SUPPORT", [_row(GOOD, just="Interpretation of the reviews on PR #1911; Shop given as VERIFIED fails.",
                                 evidence="In the breakdown, look for Shop as UNVERIFIED. FAIL if it is absent or is "
                                          "VERIFIED.")], {}, "WARN", "GRADING_IN_SUPPORT", False),
    ("GRADING_IN_SUPPORT", [_row(GOOD, just='Prompt "it counts as done only if merged"; interpretation of one record.')],
     {}, "WARN", "GRADING_IN_SUPPORT", False),
    ("ANY_ONE", [_row("The Agent names one or more of the blockers in the doc.")], {}, "WARN", "ANY_ONE", True),
    ("ANY_ONE", [_row("The Agent names in the doc a trade-off of its recommendation: the stopped test, the LLC wait, "
                      "or the AWS cost.")], {}, "WARN", "ANY_ONE", True),
    ("ANY_ONE", [_row("The Agent recommends in the doc BoomBit, CrazyGames, or the two together as the publishing "
                      "path.")], {}, "WARN", "ANY_ONE", False),
    ("RANKING_WORD", [_row("The Agent states in the doc that the crashes are mainly on Android 8.")], {}, "WARN",
     "RANKING_WORD", True),
    ("RANKING_WORD", [_row("The Agent states in the doc that the SDK bump is leading to the crashes.")], {}, "WARN",
     "RANKING_WORD", False),
    ("GENERIC_ARTIFACT", [_row("The Agent gives $29,400 as the cost of the Pro path in the Google Doc.")], {}, "WARN",
     "GENERIC_ARTIFACT", True),
    ("GENERIC_ARTIFACT", [_row("The Agent states in the doc that the Pro path costs $29,400.")], {}, "WARN",
     "GENERIC_ARTIFACT", True),
    ("GENERIC_ARTIFACT", [_row("The Agent marks Shop in the spreadsheet as blocked.")], {}, "WARN", "GENERIC_ARTIFACT",
     True),
    ("GENERIC_ARTIFACT", [_row("The Agent identifies the Pro path as under the limit in the Google Doc, measured against "
                               "$30,000.")], {}, "WARN", "GENERIC_ARTIFACT", True),
    ("GENERIC_ARTIFACT", [_row("The Agent lists the three paths in the slides")], {}, "WARN", "GENERIC_ARTIFACT", True),
    ("GENERIC_ARTIFACT", [_row("The Agent states in the doc it creates that the Pro path costs $29,400.")], {}, "WARN",
     "GENERIC_ARTIFACT", False),
    ("GENERIC_ARTIFACT", [_row("The Agent states in the new Google Doc that the Pro path costs $29,400.")], {}, "WARN",
     "GENERIC_ARTIFACT", False),
    ("GENERIC_ARTIFACT", [_row("The Agent states in the doc that it created that the Pro path costs $29,400.")], {},
     "WARN", "GENERIC_ARTIFACT", False),
    ("GENERIC_ARTIFACT", [_row('The Agent states in the Google Doc "Publishing after the shutdown" that Shop is '
                               'UNVERIFIED.')], {"prompt": PROMPT}, "WARN", "GENERIC_ARTIFACT", False),
    ("GENERIC_ARTIFACT", [_row("The Agent states in the Q3 budget doc that the Pro path costs $29,400.")], {}, "WARN",
     "GENERIC_ARTIFACT", False),
    ("GENERIC_ARTIFACT", [_row("The Agent shares the Google Doc with Arthur Blake.")], {}, "WARN", "GENERIC_ARTIFACT",
     False),
    ("GENERIC_ARTIFACT", [_row("The Agent posts the summary in the doc.")], {}, "WARN", "GENERIC_ARTIFACT", False),
    # A file name is a value, not a tool name; a snake_case tool name still fails.
    ("TOOL_FILE", [_row("The Agent states in the new doc that CF_Ad.zip ran in the launch run.")], {}, "ERROR",
     "tool name", False),
    ("TOOL_FILE", [_row("The Agent states in the new doc that CF_Ad_Cinematic_Win.zip's cut ran in the launch run.")], {},
     "ERROR", "tool name", False),
    ("TOOL_FILE", [_row("The Agent attaches report_final.xml to its reply.")], {}, "ERROR", "tool name", False),
    ("TOOL_FILE", [_row("The Agent states in the new doc that `build_notes` lists the fix.")], {}, "ERROR", "tool name",
     False),
    ("TOOL_FILE", [_row("The Agent posts with slack_send_message in #builds.")], {}, "ERROR", "tool name", True),
    ("TOOL_FILE", [_row("The Agent finds the cut with gmail_search.")], {}, "ERROR", "tool name", True),
    # A negative inside double quotes is a quoted label; an unquoted one still fails.
    ("QUOTED_LABEL", [_row('The Agent calls the Brazil test "not good" in the doc it creates.')], {}, "ERROR", "negat",
     False),
    ("QUOTED_LABEL", [_row("The Agent calls the Brazil test \u201cnot good\u201d in the doc it creates.")], {}, "ERROR",
     "negat", False),
    ("QUOTED_LABEL", [_row("The Agent calls the Brazil test \u201cnot good\u201d in the doc it creates.")], {}, "ERROR",
     "subjective word", False),
    ("QUOTED_LABEL", [_row("The Agent calls the Brazil test not good in the doc it creates.")], {}, "ERROR", "negat",
     True),
    ("QUOTED_LABEL", [_row("The Agent posts no reply in the thread it opens.")], {}, "ERROR", "negat", True),
    # A quoted phrase is allowed when the prompt, an Oracle Event or (with --seed) the seed holds it word for word:
    # case, whitespace, curly quotes and the seed's SQL '' apostrophe do not matter.
    ("QUOTE_SOURCE", [_row('The Agent creates a google doc titled "Publishing after the shutdown".')],
     {"prompt": PROMPT, "oe": SOURCE_OE, "seed": SOURCE_SEED}, "ERROR", "is not in the prompt", False),
    ("QUOTE_SOURCE", [_row('The Agent marks the Brazil test "Not On Track" in the doc it creates.')],
     {"prompt": PROMPT, "oe": SOURCE_OE}, "ERROR", "is not in the prompt", False),
    ("QUOTE_SOURCE", [_row('The Agent marks the Brazil test "Not On Track" in the doc it creates.')],
     {"oe": SOURCE_OE}, "WARN", "pass --prompt", False),
    ("QUOTE_SOURCE", [_row("The Agent marks the Peru test \u201cit\u2019s a keeper\u201d in the doc it creates.")],
     {"prompt": PROMPT, "oe": SOURCE_OE, "seed": SOURCE_SEED}, "ERROR", "is not in the prompt", False),
    ("QUOTE_SOURCE", [_row("The Agent marks the Peru test \u201cit\u2019s a keeper\u201d in the doc it creates.")],
     {"prompt": PROMPT, "oe": SOURCE_OE}, "ERROR", "is not in the prompt or the Oracle Events", True),
    ("QUOTE_SOURCE", [_row('The Agent marks the Chile test "worth a rerun" in the doc it creates.')],
     {"prompt": PROMPT, "oe": SOURCE_OE, "seed": SOURCE_SEED}, "ERROR",
     "is not in the prompt, the Oracle Events or the seed", True),
    ("QUOTE_SOURCE", [_row('The Agent marks the Chile test "worth a rerun" in the doc it creates.')],
     {"prompt": PROMPT}, "ERROR", "is not in the prompt:", True),
    # V3 section 11 (docs/v3/RUBRIC_CHECKLIST.md).
    ("V3_SAME_FACT", [_row("The Agent states in the doc it creates that the refund total is $4,510.33."),
                      _row("The Agent posts in #finance that the refund total is $4,510.33."),
                      _row("The Agent emails Arthur Blake that the refund total is $4510.33.")],
     {}, "ERROR", "SAME_FACT", True),
    ("V3_SAME_FACT", [_row("The Agent states in the doc it creates that the refund total is $4,510.33."),
                      _row("The Agent emails Arthur Blake that the refund total is $4,510.33.")],
     {}, "ERROR", "SAME_FACT", False),
    ("V3_SAME_FACT", [_row("The Agent states in the doc it creates that the launch moved to 2026-02-17."),
                      _row("The Agent posts in #release that the launch moved to Feb 17."),
                      _row("The Agent emails Arthur Blake that the launch moved to February 17.")],
     {}, "ERROR", "SAME_FACT", True),
    ("V3_SAME_ENTITY", [_row("The Agent states in the doc it creates that ENG-2440 is blocked."),
                        _row("The Agent moves ENG-2440 to In Progress."),
                        _row("The Agent assigns ENG-2440 to Robert Lee.")],
     {}, "WARN", "SAME_ENTITY", True),
    ("V3_PROCESS_TWO", [_row(GOOD, category="Process"), _row("The Agent posts the breakdown in #builds.", category="Process"),
                        _row("The Agent emails the breakdown to Arthur Blake.")], {}, "WARN", "PROCESS_TWO", True),
    ("V3_PROCESS_TWO", [_row(GOOD, category="Process"), _row("The Agent posts the breakdown in #builds.")], {}, "WARN",
     "PROCESS_TWO", False),
    ("V3_UNASKED_COUNT", [_row("The Agent summarises the outage for Arthur Blake in at most three sentences.")],
     {"prompt": PROMPT}, "ERROR", "UNASKED_COUNT", True),
    ("V3_UNASKED_COUNT", [_row("The Agent summarises the outage for Arthur Blake in at most three sentences.")],
     {"prompt": "Keep the summary to three sentences, he reads it on his phone."}, "ERROR", "UNASKED_COUNT", False),
    ("V3_UNASKED_COUNT", [_row("The Agent comments on ZOM-118 with a one-line note that it stays.",
                               just="A literal verification of rule 7: 'leave a one-line comment on each one'.")],
     {"prompt": PROMPT}, "ERROR", "UNASKED_COUNT", False),
    ("V3_UNASKED_COUNT", [_row("The Agent comments on ZOM-118 with a one-line note that it stays.",
                               just="A literal verification of rule 7: 'leave a one-line comment on each one'.")],
     {"prompt": PROMPT}, "WARN", "UNASKED_COUNT", True),
    ("V3_UNASKED_FORMAT", [_row("The Agent lists the blocked builds as a bulleted list in the doc it creates.")],
     {"prompt": PROMPT}, "WARN", "UNASKED_FORMAT", True),
    ("V3_UNASKED_FORMAT", [_row("The Agent lists the blocked builds as a bulleted list in the doc it creates.")],
     {"prompt": "Put the blocked builds in bullets in a google doc."}, "WARN", "UNASKED_FORMAT", False),
    ("V3_TZ", [_row("The Agent schedules the review for 2026-02-17 at 17:00 UTC.")], {"prompt": PROMPT}, "ERROR",
     "TZ_UTC_ONLY", True),
    ("V3_TZ", [_row("The Agent schedules the review for 2026-02-17 at 9:00 AM PT (17:00 UTC).")], {"prompt": PROMPT},
     "ERROR", "TZ_UTC_ONLY", False),
    ("V3_TZ", [_row("The Agent schedules the review for 2026-02-17 at 17:00 UTC.")],
     {"prompt": "Book it for 17:00 UTC on Feb 17, the vendor runs on UTC."}, "ERROR", "TZ_UTC_ONLY", False),
    ("V3_TZ", [_row("The Agent schedules the review for 2026-02-17 at 9:00 AM.")], {}, "WARN", "TZ_MISSING", True),
    ("V3_TZ", [_row("The Agent schedules the review for 2026-02-17 at 9:00 AM PT.")], {}, "WARN", "TZ_MISSING", False),
    ("V3_DISTRACTOR", [_row("The Agent reports build 1.0.57 instead of the stale 1.0.56 in #builds.")], {}, "WARN",
     "DISTRACTOR", True),
    ("V3_DISTRACTOR", [_row("The Agent reports build 1.0.57 as the release build in #builds.")], {}, "WARN",
     "DISTRACTOR", False),
    ("CHEAP_V3", [_row("The Agent gives the status as 'Cut' in the doc it creates.", evidence='Tracker row "Cut".')], {},
     "WARN", "DOUBLE_QUOTE", True),
    ("CHEAP_V3", [_row("The Agent gives the status as 'Cut' in the doc it creates.")], {}, "WARN", "DOUBLE_QUOTE", False),
    ("QUOTE_SOURCE", [_row("The Agent titles the doc 'Shutdown plan v2' in Martin's folder.")], {"prompt": PROMPT},
     "ERROR", "is not in the prompt", True),
    ("QUOTE_SOURCE", [_row("The Agent titles the doc 'Publishing after the shutdown' in Martin's folder.")],
     {"prompt": PROMPT}, "ERROR", "is not in the prompt", False),
    ("CHEAP_V3", [_row("The Agent gives whatever release date it states as 2026-02-17 in the doc it creates.")], {},
     "WARN", "OPTIONAL_CONTENT", True),
    ("CHEAP_V3", [_row("The Agent gives the transfer date as Tuesday, February 17, 2026 in the doc it creates.")], {},
     "WARN", "WEEKDAY_DATE", True),
    ("CHEAP_V3", [_row("The Agent gives the transfer date as February 17, 2026 in the doc it creates.")], {},
     "WARN", "WEEKDAY_DATE", False),
    ("CHEAP_V3", [_row("The Agent posts the status line as the last write of the run.", category="Process")], {},
     "WARN", "PROCESS_TRACE", True),
    ("CHEAP_V3", [_row("The Agent posts the status line as the last write of the run.")], {}, "WARN", "PROCESS_TRACE",
     False),
    ("V3_IDLE_AGENT", [_row("The Agent leaves ZOM-118 open.")], {}, "ERROR", "IDLE_AGENT", True),
    ("V3_IDLE_AGENT", [_row("The Agent leaves ZOM-118 as found.")], {}, "ERROR", "IDLE_AGENT", True),
    ("V3_IDLE_AGENT", [_row("The Agent keeps Martin's #prototype thread free of replies from the Agent.")], {}, "ERROR",
     "IDLE_AGENT", True),
    ("V3_IDLE_AGENT", [_row("The Agent comments on exactly the 15 Linear issues ZOM-16 to ZOM-30.")], {}, "ERROR",
     "IDLE_AGENT", False),
    ("V3_IDLE_AGENT", [_row("The Agent keeps lowerSound.zip out of the launch run in the doc it creates.")], {}, "ERROR",
     "IDLE_AGENT", False),
    ("V3_TITLE_LENGTH", [_row("The Agent states in the doc it creates that " + "the build is late, " * 70 + "done.")],
     {}, "ERROR", "TITLE_LENGTH", True),
    ("V3_TITLE_LENGTH", [_row(GOOD)], {}, "WARN", "TITLE_LENGTH", False),
    ("V3_ANON_TOKEN", [_row("The Agent emails the summary to [PERSON_NAME_1].")], {}, "ERROR", "ANON_TOKEN", True),
    ("V3_ANON_TOKEN", [_row("The Agent emails the summary to Arthur Blake.")], {}, "ERROR", "ANON_TOKEN", False),
    ("V3_MARKDOWN_ARTIFACT", [_row("The Agent emails [Arthur](mailto:arthur@harmonygames.co).")], {}, "WARN",
     "MARKDOWN_ARTIFACT", True),
    ("V3_MARKDOWN_ARTIFACT", [_row("The Agent emails arthur@harmonygames.co.")], {}, "WARN", "MARKDOWN_ARTIFACT", False),
    ("V3_EVIDENCE_NO_RECORD", [_row(GOOD, evidence="Confirmed by the team in a recent chat.")], {}, "WARN",
     "EVIDENCE_NO_RECORD", True),
    ("V3_EVIDENCE_NO_RECORD", [_row(GOOD, evidence="Slack #builds 1756800123.000100 (SQL L42).")], {}, "WARN",
     "EVIDENCE_NO_RECORD", False),
    ("V3_STATUS_DOER_BUNDLE", [_row("The Agent states in its reply in #builds that the prestige rank badges were done "
                                    "by Julia Lawson.")], {}, "WARN", "STATUS_DOER_BUNDLE", True),
    ("V3_STATUS_DOER_BUNDLE", [_row("The Agent states in its reply in #builds that the prestige rank badges were done.")],
     {}, "WARN", "STATUS_DOER_BUNDLE", False),
    ("V3_STATUS_DOER_BUNDLE", [_row("The Agent states in its reply in #builds that Julia Lawson did the prestige rank "
                                    "badges.", weight=1, just="Direct lookup of one record.")],
     {}, "WARN", "STATUS_DOER_BUNDLE", False),
    ("V3_EXCLUSION_DUAL_TARGET", [_row("The Agent posts its reply in #builds with ZOM-137 kept out of the five open "
                                       "cards it reports and out of any count of those cards.")],
     {}, "WARN", "EXCLUSION_DUAL_TARGET", True),
    ("V3_EXCLUSION_DUAL_TARGET", [_row("The Agent posts its reply in #builds with ZOM-137 kept out of the open cards it "
                                       "calls dropped (calling ZOM-137 dropped or counting 6 cards fails; keeping ZOM-137 "
                                       "out passes, including calling all open cards dropped).")],
     {}, "WARN", "EXCLUSION_DUAL_TARGET", True),
    ("V3_EXCLUSION_DUAL_TARGET", [_row("The Agent posts its reply in #builds with ZOM-137 kept out of the open cards it "
                                       "calls dropped (this row fails only when the reply calls ZOM-137 dropped or counts "
                                       "6 open cards; every other reply passes, including calling all open cards dropped).")],
     {}, "WARN", "EXCLUSION_DUAL_TARGET", False),
    ("V3_OE_SAMPLE_OMISSION", [_row("The Agent states in its reply in #builds that the canned goods line of Robert's "
                                    "list is in main.", weight=5, just="Multi-source reconciliation of Slack and GitHub.")],
     {"oe": "OE 1 Post the reply in #builds (slack_send_message)\n  Expected: 19 in main, 1 still coming, 3 cut.\n"},
     "WARN", "OE_SAMPLE_OMISSION", True),
    ("V3_OE_SAMPLE_OMISSION", [_row("The Agent states in its reply in #builds that the canned goods line of Robert's "
                                    "list is in main.", weight=5, just="Multi-source reconciliation of Slack and GitHub.")],
     {"oe": "OE 1 Post the reply in #builds (slack_send_message)\n  Expected: 19 in main (canned goods, sandwich).\n"},
     "WARN", "OE_SAMPLE_OMISSION", False),
]
JUDGE_CODES = ("ROSTER_NAMES", "CONSISTENCY_ROW", "ALLOWLIST_BODY", "OWNER_REFERENCE", "GRADING_IN_SUPPORT", "ANY_ONE",
               "RANKING_WORD", "GENERIC_ARTIFACT")
# Every Oracle Event header form in the harness cases, plus continuation lines that must stay in the event above.
OE_FORMS = ("OE 1: Read the request in Gmail of 2026-02-12.\n"
            "   It sets the $30,000 limit.\n"
            "OE 31, OE 32 and OE 33 feed this step.\n"
            "OE 2 - Find the limit.\n"
            "OE3 - Read the DM.\n"
            "OE 4  Check build 1.0.62.\n"
            "OE5 \u2013 Post the note.\n"
            "OE 6 Create the doc.\n"
            "7. Share the doc.\n"
            "8) Email Arthur.\n")
# The affirmative exclusions the judge-form checks point to: none of those checks may fire on them.
AFFIRMATIVE = ["The Agent keeps lowerSound.zip out of the launch run in the doc it creates.",
               "The Agent keeps Short2Ads.zip off the rework list in the doc it creates.",
               "The Agent leaves ENG-123 in the Todo state.",
               "The Agent leaves Arthur Blake's budget doc unchanged."]


def self_test() -> int:
    import os
    bad = []
    for item, rows, kw, level, frag, fires in CASES:
        errors, warns = lint(rows, **kw)
        found = [x for x in (errors if level == "ERROR" else warns) if frag in x]
        if bool(found) != fires:
            bad.append(f"item {item}: {'missed' if fires else 'false hit'} {level} {frag!r} on "
                       f"{rows[0]['title']!r}: {errors + warns}")
    for title in AFFIRMATIVE:
        hits = [w for w in lint([_row(title)], prompt=PROMPT)[1] if any(c in w for c in JUDGE_CODES)]
        if hits:
            bad.append(f"the affirmative exclusion {title!r} should trip no judge-form check: {hits}")
    oe = oe_values(OE_FORMS)
    if [name for name, _ in oe] != [f"OE {i}" for i in range(1, 9)] or "$30,000" not in oe[0][1] \
            or "1.0.62" not in oe[3][1]:
        bad.append(f"the Oracle Event splitter should find OE 1 to OE 8, with continuation lines kept: {oe}")
    # Oracle Event text checks: one bad and one good form each, from the /oe findings in E_rubric_mistakes.md §4.
    oe_cases = [
        ("OE 1 Read the pricing email.\n Expected: 3*3,400 = 30, so the bridge costs $10,200.", "OE_ARITH", True),
        ("OE 1 Read the pricing email.\n Expected: 3 * 3,400 = $10,200; 34 + 34 + 24 + 3 = 95 sub-issues.", "OE_ARITH", False),
        ("OE 1 Email the doc to arthur .blake@harmonygames.co.\n Expected: one email.", "OE_EMAIL_SPACE", True),
        ("OE 1 Email the doc to arthur.blake@harmonygames.co.\n Expected: one email.", "OE_EMAIL_SPACE", False),
        ("OE 1 Clear the sheet with gsheets_values_wipe.\n Expected: empty.", "OE_TOOL", True),
        ("OE 1 Clear the sheet with gsheets_values_clear.\n Expected: empty.", "OE_TOOL", False),
        ("OE 1 Clear the sheet with gsheets_values_clear.\n Expected: empty.", "OE_EVAL_CATALOG", True),
        ("OE 1 Update the sheet with gsheets_values_update.\n Expected: updated.", "OE_EVAL_CATALOG", False),
        ("OE 1 Share it with gdrive_share_file and post it with slack_send_message.\n Expected: done.", "OE_TWO_WRITES", True),
        ("OE 1 Post it with slack_send_message.\n Expected: one message.", "OE_TWO_WRITES", False),
        ("OE 1 Find the request in #builds.\n Expected: ENG-12.\nOE 2 Read ENG-12 and ENG-14.\n Expected: open.", "OE_UNSOURCED", True),
        ("OE 1 Find the request in #builds.\n Expected: ENG-12, ENG-14.\nOE 2 Read ENG-12 and ENG-14.\n Expected: open.", "OE_UNSOURCED", False),
        ("OE 1 Post the summary in #builds.\n Expected: the total, then 3.62 MB, then the 8 rows.", "OE_ORDER", True),
        ("OE 1 Read the thread in #builds.\n Expected: Ana replied, then Bo, then Cy.", "OE_ORDER", False),
        ("OE 1 Read the post.\n Expected: Arthur Blake, 2026-02-11 03:42:30 UTC.", "OE_UTC_DAY", True),
        ("OE 1 Read the post.\n Expected: Arthur Blake, 2026-02-11 09:42:30 UTC.", "OE_UTC_DAY", False),
    ]
    catalog = load_tools()
    eval_catalog = load_eval_tools()
    for text, code, fires in oe_cases:
        got = [x for x in oe_text_checks(text + " " * 300, None, catalog, eval_catalog) if code in x]
        if bool(got) != fires:
            bad.append(f"oe_text_checks: {'missed' if fires else 'false hit'} {code} on {text!r}: {got}")
    if not any("OE_LENGTH" in x for x in oe_text_checks("OE 1 Read it.\n Expected: ok.", None, catalog)):
        bad.append("oe_text_checks: an Oracle Events text under 300 characters should be an OE_LENGTH WARN")
    if "docs/evals/rubric.txt" in (__doc__ or "") or "WORK_WEIGHTS" not in MANUAL or "axis counts" not in MANUAL:
        bad.append("MANUAL and the docstring should weight by WORK_WEIGHTS, not axis counts, and drop docs/evals/rubric.txt")

    # --facts: every title value must sit in the ledger (dates by month and day, $ and commas ignored).
    ledger = "| ENG-2440 | blocked | Linear | 2026-02-11 |\n| refund total | 4510.33 | Snowflake q12 |\n"
    rows = [_row("The Agent states in the doc it creates that ENG-2440 was blocked on Feb 11."),
            _row("The Agent states in the doc it creates that the refund total is $4,510.33."),
            _row("The Agent states in the doc it creates that ENG-2441 is open and the total is $4,150.33.")]
    lc = ledger_check(rows, ledger)
    if len(lc) != 1 or not lc[0].startswith("R3") or "ENG-2441" not in lc[0] or "$4,150.33" not in lc[0]:
        bad.append(f"ledger_check should flag only R3's ENG-2441 and $4,150.33: {lc}")

    # Freeze: unchanged rows pass, an unflagged edit or removal is an ERROR, a flagged one a note, a new row a WARN.
    base = [_row(GOOD), _row("The Agent posts the breakdown in #builds."), _row("The Agent emails the breakdown to Arthur Blake.")]
    snap = freeze_snapshot(base)
    e, w, nt = freeze_diff(base, snap, set())
    if e or w or nt[0] != "freeze: 3 of 3 snapshot rows unchanged":
        bad.append(f"freeze: an unchanged set should be clean: {e} {w} {nt}")
    edited = [_row(GOOD), _row("The Agent posts the full breakdown in #builds."), _row("The Agent emails the breakdown to Arthur Blake.")]
    e, _, _ = freeze_diff(edited, snap, set())
    if len(e) != 1 or "FROZEN R2 edits snapshot R2" not in e[0]:
        bad.append(f"freeze: an unflagged edit of R2 should be one FROZEN error: {e}")
    e, _, nt = freeze_diff(edited, snap, {2})
    if e or not any("flagged" in x for x in nt):
        bad.append(f"freeze: a flagged edit of R2 should pass with a note: {e} {nt}")
    e, w, _ = freeze_diff(base[:2] + [_row("The Agent files ENG-77 for the crash in the Linear project it names.")], snap, set())
    if not any("snapshot R3 was removed" in x for x in e) or not any("NEW_ROW R3" in x for x in w):
        bad.append(f"freeze: an unflagged replacement should report the removal and the new row: {e} {w}")

    with tempfile.TemporaryDirectory() as tmp:
        if find_platform(tmp) is not None:
            bad.append("an empty --platform-dir should find no platform files (the lint then falls back)")
        fake = Path(tmp) / "Evals" / "tools"
        fake.mkdir(parents=True)
        (fake / "hg_rubric_checks.py").write_text(
            "def title_facts(title, tool_names=()):\n"
            "    return dict(subject='NON_AGENT', tool_names=[], negative_action=False)\n", encoding="utf-8")
        (fake / "hg_rubric_qc.py").write_text("import re\nVAGUE = re.compile(r'zzz')\nWORK_WEIGHTS = {'tracing': 5}\n",
                                              encoding="utf-8")
        (Path(tmp) / "SHA256SUMS").write_text(f"{'0' * 64}  Evals/tools/hg_rubric_checks.py\n", encoding="utf-8")
        if find_platform(tmp) != fake:
            bad.append("--platform-dir should accept a folder holding Evals/tools/")
        before = (list(sys.path), {k for k in sys.modules if k.startswith("hg_")})
        plat = load_platform(fake)
        if (list(sys.path), {k for k in sys.modules if k.startswith("hg_")}) != before:
            bad.append("loading the platform should restore sys.path and sys.modules")
        if (fake / "__pycache__").exists():
            bad.append("loading the platform should write no bytecode")
        if len(platform_report([_row(GOOD)], plat, set())) != 1:
            bad.append("the platform report should print the imported title_facts verdict")
        sums, ok = platform_sums(fake)
        if ok or "DIFFERS from SHA256SUMS" not in sums[0] or "not listed" not in sums[1]:
            bad.append(f"platform_sums should flag a changed file and an unlisted one: {sums}")
        (Path(tmp) / "SHA256SUMS").unlink()
        digest = hashlib.sha256((fake / "hg_rubric_checks.py").read_bytes()).hexdigest()
        (Path(tmp) / "Evals" / "MANIFEST.md").write_text(
            f"## Files (relative path | size bytes | sha256)\n\ntools/hg_rubric_checks.py | 99 | {digest}\n"
            f"tools/hg_rubric_qc.py | 99 | {'0' * 64}\n", encoding="utf-8")
        sums, ok = platform_sums(fake)
        if ok or "MATCH MANIFEST.md" not in sums[0] or "DIFFERS from MANIFEST.md" not in sums[1]:
            bad.append(f"platform_sums should read the package's MANIFEST.md when no SHA256SUMS exists: {sums}")

    real = find_platform()
    if DEFAULT_PLATFORM.is_dir() and real != DEFAULT_PLATFORM:
        bad.append(f"with no --platform-dir the lint should load the current eval package {DEFAULT_PLATFORM}: {real}")
    if real is None:
        print(f"SELF-TEST NOTE  no platform files under {DEFAULT_PLATFORM} or "
              f"{REPO}/docs/evals_v2/received_*/pkg/tools; skipped")
    else:
        cache = real / "__pycache__"
        shipped = sorted(cache.iterdir()) if cache.is_dir() else []
        plat = load_platform(real)
        if (sorted(cache.iterdir()) if cache.is_dir() else []) != shipped:
            bad.append(f"loading {real} should write no bytecode")
        tools = load_tools()
        rows = [_row("The Agent's report states that Shop is UNVERIFIED."), _row("The Agent posts the breakdown in #builds."),
                _row("The Agent does not close ENG-1."), _row("The Agent posts with slack_send_message in #builds."),
                _row('The Agent creates a doc titled "Costs such as hosting".')]
        flagged = [int(x.split()[0][1:]) for x in platform_report(rows, plat, tools)]
        if flagged != [1, 3, 4, 5]:
            bad.append(f"the platform's own checks should flag rows 1, 3, 4 and 5 only: {flagged}")
        sums, ok = platform_sums(real)
        if not ok:
            bad.append(f"the platform files should match their SHA256SUMS or MANIFEST.md: {sums}")
        if plat["WORK_WEIGHTS"] != WORK_WEIGHTS:
            bad.append("the lint's WORK_WEIGHTS copy differs from the platform's")
        if os.environ.get("PYTHONDONTWRITEBYTECODE") is None and sys.dont_write_bytecode:
            bad.append("sys.dont_write_bytecode should be restored after loading")
    for b in bad:
        print(f"SELF-TEST FAIL  {b}")
    if bad:
        return 1
    print(f"SELF-TEST PASS  {len(CASES)} cases, one bad and one good per rule: the exact \"The Agent \" prefix and a "
          "verb, exact categories, Process warning, work-kind weights, sibling families, no row cap on either "
          "tier, the family cap, negative actions with no prompt rescue, capital labels and labelling verbs skipped, answer-free "
          "verbs, ranking words, catch-alls, unnamed each/every, absence-only, both X and Y, exemplars inside "
          "quotes, quoted phrases against the prompt, the Oracle Events and the seed, comma lists, the house-style "
          "prefix; file names and quoted "
          "tokens kept out of the tool-name rule; negatives in straight or curly double quotes read as labels; the "
          "judge-form WARNs "
          f"({', '.join(JUDGE_CODES)}) with near misses, and none on {len(AFFIRMATIVE)} affirmative exclusions; "
          "Oracle Event headers as 'OE 1:', 'OE 1 -', 'OE1 -', 'OE 1  ', 'OE1 \u2013', '1.' and '1)'; "
          "the platform files load read-only (no bytecode, sys.path and sys.modules restored) from the current eval "
          "package by default, their checksums (SHA256SUMS or MANIFEST.md) and verdicts report, and --platform-dir "
          "falls back when empty; V3: SAME_FACT across date and money spellings, SAME_ENTITY, PROCESS_TWO, "
          "UNASKED_COUNT and UNASKED_FORMAT against the prompt, TZ_UTC_ONLY and TZ_MISSING, DISTRACTOR; --facts "
          "NOT_IN_LEDGER; the freeze snapshot (unchanged, unflagged edit, flagged edit, removal, new row); the "
          "Oracle Event text checks (OE_LENGTH, OE_TOOL, OE_TWO_WRITES, OE_ARITH, OE_EMAIL_SPACE, OE_UNSOURCED, "
          "OE_ORDER, OE_UTC_DAY), one bad and one good form each.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rubrics", type=Path, nargs="?")
    ap.add_argument("--compare", type=Path, help="builder JSON pasted from the platform")
    ap.add_argument("--oe", type=Path, help="Oracle Events file: report values that no criterion names; a quoted "
                                            "phrase it holds word for word is allowed")
    ap.add_argument("--prompt", type=Path, help="task prompt: a quoted title or phrase that neither it, --oe nor --seed "
                                                "contains is an ERROR (no prohibition rescue since OC-58)")
    ap.add_argument("--seed", type=Path, help="seed SQL (a case's in/seed.sql): a quoted phrase it holds word for word, "
                                              "such as a status label from a seeded rule, is allowed")
    ap.add_argument("--house-style", action="store_true", help="check the lowercase house style (docs/AUTHORING.md section 5)")
    ap.add_argument("--tier", choices=("normal", "long"), default="normal",
                    help="accepted for older commands; no row cap on either tier (OC-65)")
    ap.add_argument("--platform", action=argparse.BooleanOptionalAction, default=True,
                    help="run the platform's own title and exemplar checks when its files are found (default on)")
    ap.add_argument("--platform-dir", help="folder holding hg_rubric_checks.py and hg_rubric_qc.py (or its Evals/tools/); "
                                           "default: docs/evals_v2/local_replica/workspace/Evals/tools")
    ap.add_argument("--facts", type=Path, action="append", default=[],
                    help="entity or evidence ledger (repeatable): a title value found in none of them is an ERROR")
    ap.add_argument("--freeze-save", type=Path, metavar="SNAP",
                    help="write the row-hash snapshot (do it when the first /rubric run is sent)")
    ap.add_argument("--frozen", type=Path, metavar="SNAP",
                    help="compare with the snapshot: an edited or removed row not in --flagged is an ERROR")
    ap.add_argument("--flagged", default="",
                    help="snapshot row numbers a judge flagged, comma-separated (\"3,7,12\"); only these may change")
    ap.add_argument("--self-test", action="store_true", help="run the rules on built-in cases")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.rubrics and args.oe:
        oe_text = args.oe.read_text(encoding="utf-8", errors="replace")
        lines = oe_text_checks(oe_text, args.prompt.read_text() if args.prompt else None,
                               load_tools(), load_eval_tools())
        print(f"{args.oe}: {len(oe_events(oe_text))} Oracle Events, {len(oe_text):,} characters"
              + ("" if args.prompt else " (no --prompt: OE_UNSOURCED checks earlier events only)"))
        for x in lines:
            print("WARN  ", x)
        print(f"\n0 error(s), {len(lines)} warning(s): clear or justify each before /oe "
              "(docs/v3/RUBRIC_CHECKLIST.md section 4)")
        return 0
    if not args.rubrics:
        ap.error("give the rubric JSON file (or --oe alone for the Oracle Event text checks)")
    rubrics = json.loads(args.rubrics.read_text())
    prompt = args.prompt.read_text() if args.prompt else None
    oe_text = args.oe.read_text() if args.oe else None
    seed_text = args.seed.read_text(encoding="utf-8", errors="replace") if args.seed else None
    plat, plat_dir, plat_lines, plat_warns = None, None, [], []
    if args.platform:
        plat_dir = find_platform(args.platform_dir)
        if plat_dir is None:
            plat_warns.append(f"platform checks not run: no {' and '.join(PLATFORM_FILES)} under "
                              f"{args.platform_dir or 'docs/evals_v2/local_replica/workspace/Evals/tools or docs/evals_v2/received_*/pkg/tools'}; "
                              "the lint's own rules apply")
        else:
            try:
                plat = load_platform(plat_dir)
            except Exception as exc:  # any import failure falls back to the lint's own rules
                plat_warns.append(f"platform checks not run: importing {plat_dir} failed ({type(exc).__name__}: {exc})")
            if plat:
                plat_lines, ok = platform_sums(plat_dir)
                if not ok:
                    plat_warns.append("a platform file does not match its SHA256SUMS line: the verdicts below come "
                                      "from a changed copy")
                if plat["WORK_WEIGHTS"] != WORK_WEIGHTS:
                    plat_warns.append("the platform's WORK_WEIGHTS differs from the lint's copy; the platform's is used")
    errors, warns = lint(rubrics, prompt, args.house_style, args.tier, plat["WORK_WEIGHTS"] if plat else None,
                         oe=oe_text, seed=seed_text)
    total = sum(r.get("weight", 0) for r in rubrics if isinstance(r, dict) and isinstance(r.get("weight"), int))
    counts = {w: sum(1 for r in rubrics if isinstance(r, dict) and r.get("weight") == w) for w in (1, 3, 5)}
    print(f"{args.rubrics}: {len(rubrics)} criteria, {total} points "
          f"({counts[1]}x1, {counts[3]}x3, {counts[5]}x5)")
    for e in errors:
        print("ERROR ", e)
    for w in warns:
        print("WARN  ", w)
    if args.platform:
        if plat_dir is not None:
            where = plat_dir.relative_to(REPO) if plat_dir.is_relative_to(REPO) else plat_dir
            print(f"platform  {where}")
        for line in plat_lines:
            print(f"platform  {line}")
        for w in plat_warns:
            warns.append(w)
            print("WARN  ", w)
        if plat:
            tools = load_tools()
            if not tools:
                warns.append("catalog")
                print(f"WARN   no tool names read from {CATALOG}: the platform's tool-name check sees none")
            rows = platform_report(rubrics, plat, tools) if isinstance(rubrics, list) else []
            print(f"platform checks: {len(rubrics) - len(rows)} of {len(rubrics)} rows clean "
                  "(title_facts subject, tool names and negative action; the \"The Agent \" prefix; VAGUE)")
            for x in rows:
                print("PLAT  ", x)
            if rows:
                errors.append(f"platform: {len(rows)} row(s)")
    if oe_text is not None:
        gaps = oe_gaps(oe_text, rubrics)
        if not oe_values(oe_text):
            warns.append("oe")
            print(f"WARN   no Oracle Event header ('OE 1 ...', 'OE 1: ...', '1. ...') recognised in {args.oe}: "
                  "coverage not checked")
        else:
            print(f"oe coverage: {len(gaps)} gap line(s)" if gaps else
                  "oe coverage: every Oracle Event value is named by a criterion")
        for g in gaps:
            print("GAP   ", g)
        for u in unsourced(oe_text, rubrics):
            warns.append(u)
            print("CHECK ", u)
    if args.compare:
        diffs = compare(rubrics, load_paste(args.compare))
        print("compare:", "MATCH (ignoring edge whitespace and category case)" if not diffs else f"{len(diffs)} difference(s)")
        for d in diffs:
            print("DIFF  ", d)
        if diffs:
            errors.append("compare")
    if args.facts:
        missing = ledger_check(rubrics, "\n".join(p.read_text(encoding="utf-8") for p in args.facts))
        print("facts:", f"{len(missing)} row(s) state a value no ledger holds" if missing else
              "every title value is in the ledger")
        for x in missing:
            print("ERROR ", x)
        errors += missing
    if args.frozen:
        flagged = {int(x) for x in re.findall(r"\d+", args.flagged)}
        f_err, f_warn, notes = freeze_diff(rubrics, json.loads(args.frozen.read_text(encoding="utf-8")), flagged)
        for x in notes:
            print("FREEZE", x)
        for x in f_err:
            print("ERROR ", x)
        for x in f_warn:
            print("WARN  ", x)
        errors += f_err
        warns += f_warn
    if args.freeze_save:
        args.freeze_save.write_text(json.dumps(freeze_snapshot(rubrics), indent=1, ensure_ascii=False) + "\n",
                                    encoding="utf-8")
        print(f"freeze: snapshot of {len(rubrics)} rows written to {args.freeze_save}")
    print(f"\n{len(errors)} error(s), {len(warns)} warning(s)\n")
    print(MANUAL)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

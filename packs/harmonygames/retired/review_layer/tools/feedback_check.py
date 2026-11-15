#!/usr/bin/env python3
"""feedback_check: the human-voice and no-invented-facts check on a review's feedback box.

    python3 tools/feedback_check.py review      reads the FEEDBACK block in 10_review.md
    python3 tools/feedback_check.py --text feedback.txt --folder review
    python3 tools/feedback_check.py --self-test

The rules (house, docs/V2_MIGRATION.md OC-47, which amends OC-32's feedback clause):
  length       at least 50 words; no maximum, the length follows the content
  internal     no internal file names, folders or tool names; saying what we changed, what was
               rerun and where the task stands is allowed, as in QC's own feedback
  format       plain prose in numbered sections; no headings, tables, bold or code
  voice        the usual generated-text tells are flagged: long dashes, arrows, ellipses, stock
               openers and closers, very long sentences
  facts        every ID, email, channel, amount and date in the feedback must appear somewhere in
               the review folder (the author's slots, entity_ledger.md, 8_checks.md, 12_edits.txt,
               every saved query result, and the council's specialist, row and master files), so a
               rewrite cannot introduce a record the review never held

ERROR lines fail the check (exit 1). WARN lines are for a second read, not a block. After it passes,
a fresh reader who has not seen the review reads the box once: does every sentence say something the
author can act on, and does it sound like a colleague wrote it?
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MIN_WORDS, LONG_SENTENCE = 50, 35

INTERNAL = [
    (r"\b[\w-]+\.(?:txt|json|md|sql|csv|py)\b", "names a file"),
    (r"\b(?:queries|evidence|review)/", "names a folder"),
    (r"\b(?:8_checks|12_edits|11_qc_review|entity_ledger|review_verify|count_calls|rubric_lint|prompt_check)\b",
     "names an internal tool or file"),
]

FORMAT = [
    (r"(?m)^\s*#", "a markdown heading"),
    (r"(?m)^\s*\|", "a table row"),
    (r"\*\*|__", "bold"),
    (r"`", "code formatting"),
]

VOICE = [
    (r"\u2014|\u2013", "a long dash; use a comma, a full stop or 'and'"),
    (r"->|\u2192|=>", "an arrow; write the sentence out"),
    (r"\u2026|\.\.\.", "an ellipsis"),
    (r"(?i)\b(?:delve|tapestry|leverage|utili[sz]e|seamless(?:ly)?|robust|meticulous(?:ly)?)\b", "a stock word"),
    (r"(?i)\b(?:it(?:'s| is) worth noting|it(?:'s| is) important to note|in summary|in conclusion|overall,|to summari[sz]e)",
     "a stock phrase"),
    (r"(?i)\b(?:i hope this helps|let me know if|feel free to|happy to help)\b", "a chat closer"),
    (r"(?i)^(?:great|excellent|fantastic) (?:job|work|task)\b", "a stock opener before the substance"),
    (r"[^\x00-\x7f]", "a non-ASCII character that may not paste cleanly"),
]

FACT_PATTERNS = [
    (r"\b[\w.+-]+@[\w-]+\.[\w.]+\b", "email"),
    (r"(?<![\w-])#[a-z0-9][a-z0-9_-]{2,}", "channel"),
    (r"\b[A-Z]{2,6}-\d{2,6}\b", "ticket or record id"),
    (r"\b(?=[A-Z0-9]*\d)[A-Z][A-Z0-9]{8,11}\b", "Slack-style id"),
    (r"\b[0-9a-f]{12,}\b", "hex id"),
    (r"\$\s?\d[\d,]*(?:\.\d+)?[kKmM]?\b", "amount"),
    (r"\b\d{4}-\d{2}-\d{2}\b", "date"),
    (r"\b\d{1,3}(?:,\d{3})+(?:\.\d+)?\b|\b\d+\.\d+\b", "figure"),
]

SOURCES = ["2_author_prompt.txt", "3_author_seed.sql", "4_author_oracle_events.txt",
           "5_author_rubrics.json", "6_author_forms.txt", "entity_ledger.md", "8_checks.md",
           "12_edits.txt", "1_intake.md", "7_verifier.md"]


def extract(review_md: str) -> str:
    m = re.search(r"---8<--- FEEDBACK ---8<---\n(.*?)\n?---8<--- END FEEDBACK ---8<---", review_md, re.S)
    if not m:
        raise SystemExit("feedback_check: no FEEDBACK block in 10_review.md")
    return m.group(1).strip()


def corpus(folder: Path) -> str:
    parts = []
    for name in SOURCES:
        p = folder / name
        if p.exists():
            parts.append(p.read_text(encoding="utf-8", errors="replace"))
    extra = []
    if (folder / "queries").is_dir():
        extra += sorted((folder / "queries").rglob("*.result.json"))
    if (folder / "council").is_dir():
        extra += sorted(p for p in (folder / "council").rglob("*")
                        if p.suffix in (".md", ".json") and "briefs" not in p.parts)
    for p in extra:
        parts.append(p.read_text(encoding="utf-8", errors="replace"))
    return "\n".join(parts)


def norm_amount(s: str) -> str:
    return re.sub(r"[\s$,]", "", s).lower()


def word_count(text: str) -> int:
    return len(text.split())


def check(text: str, source: str | None) -> tuple[list[str], list[str]]:
    errors, warns = [], []
    n = word_count(text)
    if n < MIN_WORDS:
        errors.append(f"{n} words, under {MIN_WORDS}: say what was checked and found, even on a clean task")
    for pat, why in INTERNAL:
        for m in re.finditer(pat, text):
            errors.append(f"{why}: '{m.group(0)}'")
    for pat, why in FORMAT:
        if re.search(pat, text):
            errors.append(f"uses {why}")
    for pat, why in VOICE:
        for m in re.finditer(pat, text, re.M):
            warns.append(f"{why}: '{m.group(0)}'")
    for s in re.split(r"(?<=[.!?])\s+", text):
        k = len(s.split())
        if k > LONG_SENTENCE:
            warns.append(f"a {k}-word sentence: '{' '.join(s.split()[:8])} ...'")
    if source is not None:
        flat = source.lower()
        amounts = {norm_amount(a) for a in re.findall(r"\$\s?\d[\d,]*(?:\.\d+)?", source)}
        amounts |= {norm_amount(a) for a in re.findall(r"\b\d[\d,]*\.\d+\b|\b\d{1,3}(?:,\d{3})+\b", source)}
        seen = set()
        for pat, kind in FACT_PATTERNS:
            for m in re.finditer(pat, text):
                tok = m.group(0)
                if tok in seen:
                    continue
                seen.add(tok)
                if kind in ("amount", "figure"):
                    ok = norm_amount(tok).rstrip("kKmM") in amounts or tok.lower() in flat
                else:
                    ok = tok.lower() in flat
                if not ok:
                    errors.append(f"{kind} '{tok}' appears nowhere in the review folder: check it or drop it")
    return errors, warns


def report(errors: list[str], warns: list[str], words: int) -> int:
    for e in errors:
        print(f"ERROR  {e}")
    for w in warns:
        print(f"WARN   {w}")
    if errors:
        print(f"FEEDBACK CHECK FAIL  {len(errors)} error(s), {len(warns)} warning(s), {words} words")
        return 1
    print(f"FEEDBACK CHECK PASS  {words} words, {len(warns)} warning(s) to read once more")
    return 0


def self_test() -> int:
    source = ("criterion 7 requires ENG-2210 as open; ENG-2210 closed 2026-02-03. "
              "#winddown says $4,390.62. Leonard Hayes leonard.hayes@harmonygames.co")
    good = ("Score 2, because the rubric misses part of the ask. The prompt asks for every open "
            "ticket, and criterion 7 still counts ENG-2210 as open, but it was closed on 2026-02-03, "
            "so the right count is 13 and a correct answer fails that line. The prompt also asks "
            "Leonard Hayes to get the summary, and no criterion checks what that message says. Add a "
            "content criterion for it, naming the $4,390.62 figure from #winddown. The prompt itself "
            "reads naturally and the Oracle Events follow a path that works.")
    edits = ("Rated 2/5. Two QC rows fail, Rubric Coverage and Prompt Clarity, and the rubric gap sets "
             "the score.\n\n"
             "1. Rubric Coverage (Fail). The prompt asks for every open ticket, and criterion 7 still "
             "counts ENG-2210 as open. It was closed on 2026-02-03, so the right count is 13 and a "
             "correct answer fails that line. Fix: count only the tickets that are open today.\n\n"
             "2. Prompt Clarity (Non-fail). The prompt asks Leonard Hayes to get the summary but never "
             "says where. A run that posts it in a DM and a run that emails it both read the prompt "
             "fairly. Fix: name the channel, or say that any route is fine.\n\n"
             "3. Oracle Events Accuracy (Non-fail). The events follow a path that works, but none of "
             "them sends the summary to leonard.hayes@harmonygames.co. Fix: add that event.\n\n"
             "What held up: the $4,390.62 figure from #winddown reproduces, and the persona can see "
             "every record the answer needs.\n\n"
             "What we changed: we changed criterion 7 and added a content criterion for the summary, "
             "and our edits are listed in the forms. We reran the six baselines with the updated rubric "
             "after our fix, and the task now holds its bands with no run perfect.\n\n"
             "For your next task: check every status you grade against the record that last changed "
             "it, and name the route for every message the prompt asks for.")
    bad = ("Overall, the task is robust \u2014 we fixed criterion 7 in 5_rubrics_edited.json, see "
           "review/queries and rubric_lint. ENG-9999 is wrong. **Bold** text.")
    e1, w1 = check(good, source)
    e2, w2 = check(bad, source)
    e3, w3 = check(edits, source)
    _, w4 = check(" ".join(["word"] * 40) + ".", None)
    fails = []
    if e1:
        fails.append(f"clean sample raised errors: {e1}")
    if e3:
        fails.append(f"sample that says what we changed raised errors: {e3}")
    if word_count(edits) <= 200:
        fails.append(f"sample that says what we changed is {word_count(edits)} words; it must exceed 200")
    want = ["names a file", "names a folder", "names an internal tool", "ENG-9999", "uses bold", "words, under"]
    for w in want:
        if not any(w in e for e in e2):
            fails.append(f"bad sample did not raise '{w}': {e2}")
    if not any("long dash" in w for w in w2) or not any("stock" in w for w in w2):
        fails.append(f"bad sample did not warn on the dash and stock words: {w2}")
    if not any("40-word sentence" in w for w in w4):
        fails.append(f"a 40-word sentence did not warn: {w4}")
    for f in fails:
        print(f"SELF-TEST FAIL  {f}")
    if fails:
        return 1
    print(f"SELF-TEST PASS  a clean sample and a {word_count(edits)}-word sample that says what we changed "
          "and reran pass; a sample with a file name, a folder, an internal tool, bold, an invented ticket "
          "and too few words fails on each; a 40-word sentence warns.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Check a review's feedback box.")
    ap.add_argument("folder", nargs="?", default="review", help="the review folder (default review/); reads the FEEDBACK block in 10_review.md")
    ap.add_argument("--text", help="check this file instead of the 10_review.md block")
    ap.add_argument("--folder", dest="facts_folder", help="with --text: the review folder to check facts against")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    folder = None
    if args.text:
        text = Path(args.text).read_text(encoding="utf-8").strip()
        if args.facts_folder:
            folder = Path(args.facts_folder)
    elif args.folder:
        folder = Path(args.folder)
        if not folder.is_dir():
            folder = REPO / args.folder
        text = extract((folder / "10_review.md").read_text(encoding="utf-8"))
    else:
        ap.print_help()
        return 2
    if not text:
        print("ERROR  the FEEDBACK block is empty")
        return 1
    source = corpus(folder) if folder else None
    if source is None:
        print("WARN   no review folder given, so facts were not checked")
    errors, warns = check(text, source)
    return report(errors, warns, word_count(text))


if __name__ == "__main__":
    sys.exit(main())

# ask_overlap fixture (P-12)

`cases.json` holds the plan's P-12 acceptance cases and the validation set: task 012 v1, task 011 v5.0, task 013 v4.6
and v5. Counts come from task 013's saved pools (`../frontload_task013/queries/proto_frontload`, window from
2025-06-01). All four designs are the same persona (Claire) on the same base, so one set of pools serves them all.

    python3 tools/ask_overlap_check.py tools/tests/fixtures/ask_overlap/cases.json \
        --pools tools/tests/fixtures/frontload_task013/queries/proto_frontload --acceptance
    python3 tools/tests/test_ask_overlap.py

## Spec format (one file, any number of designs)

| Field | Meaning |
|---|---|
| `persona_slack_id` (top level) | the persona's Slack user id; `--localdb` counts what that member can see |
| `designs[].request` | the request text as the agent reads it (mentions may be dropped) |
| `spec_titles` | every item name the request lists (rule A) |
| `title_translations` | literal translations of a title, as space-separated roots (`"ödül pano başl"`); a decider word starting with a root fires rule A |
| `request_verbs` | the design's `Request verbs:` line: the verbs the request uses for the outcomes it asks for (rule B) |
| `names` | people's names, exempt like mentions |
| `traps[].id`, `status`, `ts` | trap id; counted, spare or graded; decider time (`YYYY-MM-DD HH:MM` UTC or an epoch) |
| `decider`, `ask`, `stop`, `hold` | the seeded texts |
| `gloss` | for a decider not in English: `root+suffix=english` pairs, word for word (`altın+ı=gold`); the root is what gets counted |
| `ask_nouns` | the nouns the ask uses for its item (proposed rule D); list them blind, from the ask text alone |
| `counts` | optional frozen counts per word: `{"word": {"newer": n, "all": m}}` |
| `caught`, `route`, `outcome` | validation only: caught at the first measurement, how (search, sweep, read, unknown), and the evidence |
| `expect`, `expect_note` | acceptance only: flag, pass, or fp (flagged although it held) |

Glosses were written for this fixture; no design records one yet. The ask nouns were listed by a fresh subagent that saw
only the 20 ask texts (no decider, outcome or plan); they match the author's own list except for a few extra nouns.

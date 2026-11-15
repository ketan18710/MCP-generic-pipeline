# hgq: few pastes, safe load

The Explorer Query tab shows **one result per run**, as copyable JSON, and the universe is large. `hgq` handles both: it turns a round of read-only checks into a **small number of load-safe SQL parts**. Each part returns one row per check: `id | purpose | query | result(JSON)`.

## The loop
1. **Plan.** Write `tasks/<task>/qp/roundN.plan.json`, listing the blocks to run: probes from `probes.sql`, or custom SQL.
2. **Build.** `python3 hgq.py build tasks/<task>/qp/roundN.plan.json`
   - It writes `roundN.p1.sql`, `roundN.p2.sql`, …, each with a `.blocks.json` sidecar.
   - If everything fits in one part, it writes `roundN.sql` instead.
3. **Paste the parts one at a time.** In Database → Query, run each part. Save its JSON output next to it as `roundN.pK.result.json`.
4. **Ingest.** `python3 hgq.py ingest tasks/<task>/qp/roundN.p*.result.json`
   - Each part gets its own `roundN.pK/<id>.json` files and a `digest.md`.
   - The schema cache (`knowledge/schema_cache.json`) updates when a part contained `schema_tables`, `schema_columns` or `columns_like`.
5. **Plan the next round** from the digests.

**If a block errors on the platform** (for example, a column that doesn't exist), rebuild without it: `python3 hgq.py build <plan> --exclude ALIAS`

## Load control
Every probe carries a cost tag, and custom SQL blocks default to `heavy` unless you set `"cost"`.

| Cost | Meaning | Examples |
|---|---|---|
| light (1) | Catalog/metadata, small tables, `LIMIT` samples without ORDER BY | `schema_columns`, `table_row_estimates`, `table_sample`, Linear/Trello/Confluence lookups |
| medium (3) | A filtered scan of a big table | one user's Slack messages, one mailbox, Drive files by owner |
| heavy (6) | A regex or text scan, or an unfiltered count, on a big table | `slack_search`, `slack_message_fulltext`, `table_count`, `changelog_summary` |

**Packing rules:**
- A heavy block always runs alone in its own part.
- Light and medium blocks share a part up to `--budget` (default 10).
- Use `--single` only when you're sure the whole round is light.

**Keep load down:**
- Filter by time windows (`since` / `until`).
- Keep `LIMIT`s and `maxlen` small.
- Use `table_row_estimates` (catalog only, no scan) instead of `count(*)`.

## Failure-mechanism finders
These probes look for **natural** spots for V3's failure mechanisms in the live universe, so hurdles can go on real records (DECISIONS A1, E4.4). They don't design anything. The picking is done in `03_design_worksheet.md`.

| Probe | Mechanism | Used for |
|---|---|---|
| `mech_thread_replies` | M3 buried reply, hurdle (a) | Slack thread replies with figures or correction words beside their parent, plus `later_replies` (how many replies came after, so how buried it is) |
| `mech_gmail_threads` | M3 on email | Multi-message threads in the persona's mailbox, with first and last sender |
| `slack_search_in_channels` + a figures regex | M1 first framing (c), M2 synthesis (e) | Messages stating money, %, rates or "a × b" figures: candidate stale anchors and synthesis inputs |
| `mech_beacon_check` | H3.9(d) beacon red-team | Per-service hit counts for a term the agent would search. Run it on design terms **before seeding** |

**Unconfirmed columns.** Thread columns (`thread_parent_id`, `ts`, `thread_id`) come from the prior schema. They are read as `to_jsonb(row) ->> 'col'`, so if a column is missing the probe returns empty instead of erroring. Once `schema_columns` confirms them, switch to plain columns.

**After a universe redeploy,** run a sync block first (see `tasks/001…/qp/round3_sync.plan.json`). It checks that the IDs baked into plans still exist before any other part runs.

## Plan format
```json
{
  "name": "task001 round3",
  "universe_date": "2026-02-14",
  "defaults": {"slack_user_id": "EMPLOYEE_0016_SLACK_ID", "email": "robert@harmonygames.co"},
  "blocks": [
    {"as": "V1", "probe": "slack_users_by_id", "params": {"ids": ["EMPLOYEE_0038_SLACK_ID"]}},
    {"as": "C1", "purpose": "custom check", "mode": "value", "cost": "light",
     "sql": "SELECT jsonb_build_object('channels', (SELECT count(*) FROM slack.slack_channels))"}
  ]
}
```
- **`universe_date`** is the assignment's V3 universe date, `2025-10-01` or `2026-02-14` (anything else is
  refused). Probe windows default to it: `until=@universe` is that date and `since=@universe-105d` is 105 days
  before it. A plan without it assumes 2026-02-14 and `build` says so.
- **`defaults`** apply to any probe that declares a parameter with that name.
- **`mode`** controls how a block's result is packed:
  - `rows`: a list of row objects.
  - `row`: the first row, as an object.
  - `value`: your SELECT returns one jsonb value.
- **Custom SQL** must use literal values. `{{placeholders}}` work only inside `probes.sql`.

## Safety rules (enforced at build)
- **Every block is a single read-only `SELECT`/`WITH`.** Write and DDL keywords are rejected, and so is `;` inside a block.
- **Parameters are rendered as quoted SQL literals.** `int` and `ident` parameters are validated.
- **Table references are checked against the schema cache**, and unknown tables show a `WARN`.

## Commands
- `python3 hgq.py probes [--grep TEXT]`
- `python3 hgq.py build PLAN.json [--exclude A,B] [--budget N] [--single]`
- `python3 hgq.py ingest RESULT.json [RESULT2.json ...] [--out DIR] [--map ALIAS=probe]`
- Tests: `python3 -m unittest tests.test_hgq`

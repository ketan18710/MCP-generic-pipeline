# Must-FAIL fixtures for the stage gate (OC-108)

A gate that can PASS without checking is worse than no gate. `tools/tests/test_gate_mustfail.py` proves that each
gate can FAIL, and reruns whenever `docs/v3/STAGE_GATES.json`, a template or a tool changes.

- `design_016_v04.md`: task 016's design v0.4 (seed `f26bb9ca`), copied 2026-11-08. PM-3 killed it twice. It has 6
  counted traps where Medium needs 12, L3 at 25%, L4 and L5 at 20%, and 80% of the weight on trap rows. Gate 2.2
  passed it before OC-108. It must FAIL 2.2.
- `1_assignment.md`, `0_PERMISSION.md`: task 016's stage 0 files (Medium, universe 2025-10-01). With the templates
  they make an empty task, where every gate after stage 0 must FAIL except the vacuous ones listed in the test. Each of
  those has an earlier gate that fails first.

Never edit these files to make a test pass. A real change in what a gate accepts gets a new fixture and a dated
decision in `docs/v3/DECISIONS_V3.md`.

- `seeds/`: task 016's real seeds, copied 2026-11-08, for verify-seed's V10-V14 (OC-109). `seed_016_v03_9db25561.sql`
  (rebuilt from `task/qc/build_seed_v03_9db25561.py`, same sha) cancels the 2025-09-29 POD the base holds notes for, has
  Martin posting during his 8-12 September leave, misses Martin's copy of that notice and uses Slack file ids with I and
  O. `seed_016_v04_f26bb9ca.sql` leaves `reply_users_count` stale on two threads (the base counts a NULL-user bot reply)
  and sends the 09-16 POD notice to Frederick, who is not a guest: the two FAIL-EVAL findings of the local `/injection`
  dry run on it. `seed_016_parked_80552498.sql` fixes both and must PASS. Tasks 011, 012 and 013's final seeds (all
  platform `/injection` PASS) pass V10-V15 too. `seed_016_order_broken.sql` is the fixed build plus one block that moves a
  seeded reply before its parent and another into a different channel: V15 (and V10's latest_reply) must FAIL it.

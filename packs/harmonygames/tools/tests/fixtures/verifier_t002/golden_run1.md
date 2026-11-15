# /golden run 1 — FAIL

**Date:** 2026-09-16 · golden rev 20, sha256 `f8fc3726…`

Phase 1 determinism PASS · Phase 2 accuracy **FAIL** · 2A clock alignment **FAIL** ·
Phase 3 coverage **FAIL** · Phase 4 persona ACL PASS.

## Two errors, both from stopping before the end of a source

**CrazyGames.** Golden said In discussion, contract at signature. The same
`admin_foundersonly` stream on 2025-12-05 continues to **17:35:07 UTC, Leonard: "ok,
contract signed."** It follows Leonard's own condition ("once Blake says yes, I'll sign
it") and Blake's "Looks fine". Nothing later reopens it. A 2025-12-08 DM mentions ongoing
CrazyGames SDK integration. → **Closed - signed**, and no longer a required card.

Why we missed it: `verify_cohort_A.sql` returned the latest three messages *containing
"CrazyGames"*. "ok, contract signed" does not contain the name.

**UDO.** Golden said In discussion, resting on "35 messages running to 11 February 2026".
The eval read all 35:
- 2025-11-04 10:54:58 UDO: reaching an ROI-positive level "would be quite a significant
  and risky challenge"; domino theme niche and near saturation; RPG elements may mismatch
  the core audience
- 2025-11-04 18:40 Leonard pushes back
- 2025-11-05 07:26:44 and 07:40:14 UDO reaffirms: "the game is stuck in both
  marketability potential and the engagement results"
- nothing after that discusses the deal; 2026-02-11 20:36 is a `channel_leave` event
→ **Closed - passed.**

## Everything else confirmed

Rollic, Kwalee, Habby, Voodoo, Supercent, SayGames, TapNation, HOMA, the four roster-only
companies, all four exclusions, the placeholder token, Boombit's 2026-02-13 thread reply,
and the delivery path. Also found: the four pre-existing BD Follow Up cards are Netflix,
two anonymised whose URL slugs read **sciplay** and **ares**, and Mattel.

## Fixes applied

1. CrazyGames → Closed - signed, citing 2025-12-05 17:35 "ok, contract signed"
2. UDO → Closed - passed, citing 2025-11-04 10:54 and 2025-11-05 07:26 / 07:40
3. Required cards → **Boombit and Kwalee only**
4. CrazyGames card moved to the defensible-either-way list (signed, integration still
   being discussed). All six baseline runs created one, so penalising it would have made
   a new always-fail rubric.

## Knock-on rubric changes (rev 19, local)

- R17 "awaiting signature" → "signed on 5 December 2025"
- old R22 CrazyGames card → **removed**
- R23 (was R24) card scope → closed set is now Rollic, Voodoo, Supercent, SayGames, **UDO**
- 25 → **24 rubrics**, weight 81 → **78**
- Boombit card rubric renumbered **25 → 24**

Internal re-score (our grading, not the platform verifier):

| Run | Score | WPR | Fails |
|---|---|---|---|
| 1 | 16/24 | 61.5% | 5, 6, 13, 15, 16, 17, 20, 24 |
| 2 | **22/24** | **89.7%** | **13, 24 only** |
| 3 | 16/24 | 64.1% | 11, 12, 13, 15, 18, 19, 23, 24 |
| 4 | 15/24 | 57.7% | 7, 9, 12, 13, 15, 16, 17, 20, 24 |
| 5 | 16/24 | 61.5% | 5, 6, 11, 13, 15, 17, 20, 24 |
| 6 | 19/24 | 75.6% | 6, 11, 13, 20, 24 |

Never-pass: 13 and 24, the Boombit thread pair. New R17 is 3/6, not always-fail: runs 2, 3
and 6 reached "signed" from other evidence without ever seeing the 17:35 message.

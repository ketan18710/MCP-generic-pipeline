# Portal spend log (V3): copy to `task/BUDGET.md`

The Eval Portal budget is $350 per task (the user, 2026-10-21). It pays for the recon brief and the portal evals;
**one eval costs $10–30**. Each same-chat follow-up and confirm counts as one eval at the same price (ND-35,
the user's ruling). The Opus 5.5 pre-check, the six baselines and the verifier are paid by the platform and are not
logged here. There is no separate team QC bot: the portal review is the QC check (OC-81). Plan and stop rules:
`docs/v3/RECON_V3.md` §4. Log each eval **before it starts**, and again when it ends with the portal's figure if it
shows one; otherwise write `est 30`.

## Plan for this task

| Line | Evals | Worst case ($30) | Expected ($20) |
|---|---|---|---|
| Post-build 1-turn sandbox verifier (OC-94; cap $50) | – | 20 | 20 |
| Early sandbox turn at Explore (OC-103; skipped when the design grades no repo file or attachment, and then returns to the reserve) | – | 20 | 20 |
| `/injection`: formal + follow-up | 2 | 60 | 40 |
| `/prompt`: formal + follow-up | 2 | 60 | 40 |
| `/hardness`: formal (follow-up only per ruling ND-36) | 1 | 30 | 20 |
| `/oe`: formal + follow-up | 2 | 60 | 40 |
| `/rubric`: formal + follow-up | 2 | 60 | 40 |
| Reserve: confirms, a `/rubric` NON-FAIL re-run, the `/hardness` follow-up if needed, one re-run | 1 (2 if the early turn is skipped) / 6 | 40 | 130 |
| **Total** | **10 / 15** | **350** | **350** |

## Log (one row per eval: formal, follow-up, confirm or question)

| # | When (IST) | Command | Kind | Chat id | Input sha256 (first 8) | Evals used so far (incl. this) | Check: total + $30 × (this + planned left) ≤ 350? | Cost $ (shown or est) | Verdict | Cause class if not PASS | Reserve eval? cause | Running total $ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | | recon | brief | | | – | yes | | | | | |

**Every non-PASS eval is classified** (OC-73's classes: data, wording, UGT, easy, tooling, platform, gate), and the
row says whether a pre-flight line (`docs/v3/RECON_V3.md` §5) would have caught it. A cause no line covers becomes a
proposed pre-flight line in the task's retro.

## Stop rules

1. Before every eval, the check column must say yes; otherwise stop and decide with the user.
2. The 10th eval is the last at worst-case prices; a reserve eval needs its cause written and the local dry run (X5)
   passed on the fixed bytes. At the 11th eval, stop and rethink with the user rather than retry.
3. At most three evals per command (formal, follow-up, one confirm); a FAIL or NON-FAIL that survives its confirm is
   never sent again without the user.
4. Never two reserve evals on the same command.
5. The brief: 45 tool calls or about 30 minutes; at most three questions after it.
6. After three evals with a shown price: average $20 or less, the reserve is six evals; over $25, every confirm
   needs the user's go-ahead.

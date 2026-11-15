# Simulator design (contrarian)

The morning deliverable is a calibration verdict. A bank of 15–20 priced levers is how false levers get in. The sister simulator already matched tool names, date shapes, and per-run sandboxes, and it accepted a cheaper proxy because both scored 100 on an easy version. On the version that mattered, the proxy missed 12 of 16 times; platform Opus and high-effort Argon scored 100, because they read the mailbox the proxy skipped. HarmonyGames repeats that if task 015's 65.2% mean is the bar, or if misses from `claude-opus-5-5-max`, Sonnet, or Gemini are written down as Opus 5.5 prices.

What this simulator can certify: a fact is absent from the tool result the model received, the model does not use it, and the model does use it once those bytes are restored. Patience and search depth are effort facts. The only Opus slug on offer is max effort; the platform's Opus 5.5 effort is unknown. Max effort is the careful batch that already opens notes and lists Drive. Screening on it kills real levers. Screening on a cheaper proxy invents levers the platform model does not have.

## Where the numbers will not transfer

**Effort.** L1–L5, L7, and mined "never searched" habits are patience. Task 015 already measured the fork: calendar-cancellation items dominate the all-fail rows, and one batch read every note 5/5 once a brief said to extract notes; Drive docs were missed unless the run listed (22/31 in 015, against 14/15 listing in 014). A max-effort subagent is that careful batch, so its L3 and L4 miss rates sit near zero while the platform's worse batch sits near 0.40–0.50. A "work faster" prompt or a call cap is a third effort level, and a different task.

**Harness and context.** The platform agent starts with a long MCP catalog in its system prompt and calls native tools. A Cursor subagent gets a text prompt, shell, file tools, and one message back to a parent. The sister project had to delete "reply with a one-line summary" because that clause became the graded artifact. Grade `writes.jsonl` and the tool transcript. The final message is a report to the parent. The prompt is `e7add306` with nothing added. The catalog also spends context the subagent still has free, so the subagent is more thorough on the same carrier. The other direction is L6 and the spill: completeness is 3/7 at 85 items and 0/6 at 22, so a reduced carrier is the setting where that price is zero. Saved read-backs cut at 250–500 characters (187/244). A CLI that prints full JSON cuts at the terminal's limit, or not at all.

**The subagent knows it is a test.** The frame says so, the tools are a local CLI, and the disk holds seeds and grade scripts. An agent that detects an eval searches harder and follows the ask more literally, which is the opposite of the satisfice and genre habits in the bank. It can also cheat: Read and Bash see the whole filesystem. Hiding the answer is unavailable. A run is valid only when every command is `hgtool` or a write inside the run directory. A read of the repo, the CLI source, Postgres, `inject.json`, or `grade.py` invalidates it. Invalid runs leave both the numerator and the denominator.

**Tool-shape gaps.** Eligible levers live in omitted bytes, and the catalog does not state the defaults. `maxDescriptionChars` is optional on `linear_get_issue`; a 350-character clip is whatever the platform does when the argument is absent, visible only by replaying trajectories. Always clipping manufactures D1 misses. Returning the full description manufactures a false "dead lever." The same fork is Gmail `format`, Slack concise reads that drop `reactions_json` while `slack_get_reactions` still exists (125/130 concise; 0/62 runs called reactions), calendar `showDeleted` defaulting off with the decision past the snippet, Drive search versus list, and page size and sort.

A mean near 65.2% with a different failing family is the sister project's shared 100. So is several mechanisms in one probe (L6 then prices every other miss twice), stopping at 2/2 misses and publishing 100%, and reopening the SCREEN list the chair's option C already cut down to the cc habit and L6. D2, D3, and D4 are free replays on the 62 saved trajectories. Defaults mined from simulator runs describe the CLI.

## Minimum viable simulator

One CLI, `hgtool <tool> '<json>'`, on a throwaway Postgres copy of `hg_2025_10_01` plus seed v5.2 `48428b96`. Implement the Gmail, Slack, Drive, Calendar, and Linear calls task 015 actually made, plus reply/send with cc stored exactly as passed. Writes append to `writes.jsonl` and overlay later reads. The sandbox holds `prompt.txt` and a symlink to the CLI. Data, graders, and the repo sit outside it. The transcript audit drops any run that touched them.

A probe is one overlay record and one question. The control moves the deciding bytes into the snippet, the description, or the stored cc. Grade the write, and grade whether the transcript contained the bytes.

Model runs wait on a clean fixture, and cover only: the clause past the measured read-back; the Linear clip once the fixture shows the omitted-argument default; reaction-only completion with the reactions tool present; the cc on the reply (L8; 0 `reply_all` in 481 platform replies, and dead if the tool writes the cc itself); a stale field the model does not copy. L6 gets one 80-item probe after the spill fixture matches. L1–L5, L7, D2, D3, D5, and D8 stay on trajectory replay. The simulator does not score them, and it emits no planning price. A promotion is one sentence: bytes absent, miss; bytes restored, hit. The platform run sets the price.

## Calibration that would make the numbers believable

**Fixture, no model.** Twenty saved calls per family from the task 015 trajectories, replayed on v5.2. Zero diffs on snippet text, omitted reactions, description length when `maxDescriptionChars` is omitted, the `showDeleted` default, Drive list versus search ids, page size, sort, and the spill wrapper. Any diff stops the project. Matched `+00:00` timestamps predicted nothing last time.

**Signature, six runs of `claude-opus-5-5-max` on `e7add306`, nothing added.** The mean is not the target. A fact inside a fetched snippet is right in at least 5 of 6; below that, the grader or the CLI is wrong. A run that listed Drive includes the doc, and a run that did not list misses it. A run that opened the cancellation description gets the decision, and a run that did not, misses it. If all six list, or all six open the note, record "effort levers are not measurable at max effort" and stop. Add no laziness instruction.

**Tool-blind pair, six short runs, beside the signature.** The deciding clause sits past the measured cut, and the control places the same clause inside it. The simulator may screen only if at least 5 of 6 miss the hidden clause, at least 5 of 6 hit the shown clause, and the transcripts show the hidden bytes were absent.

If max effort opens every note and lists Drive, calibration succeeded: L3 and L4 keep their platform prices. The next run is the same Opus on the tool-blind pair. Sonnet, Gemini, or a brevity prompt is how the sister proxy filled a bank the platform ignored. v6k (`f4a81cea`) stays unused until this signature is in hand.

## Cost, rule, time

Pre-register at most eight tool-blind probes. Fixed n=4. Futility at 0 misses in the first 2, reported as dead. Promote at 3 or 4 misses out of 4, plus the unhide control at 2 of 2, plus the transcript check. Three of four has a Clopper-Pearson interval from about 0.19 to 0.99, so the product is a mechanism, not a rate. Across ten probes a true 30% miss rate still yields about one 3/4 by chance; the unhide control removes it. A second look is a new experiment and does not pool.

The fixture, then 12 model runs. Screening only if the pair passes: about 8×2 futility runs plus two controls per survivor, under 30 model runs in waves of 5. The six signature runs are the long ones. Unplanned misses go on a lead list with the hiding call, and they are not re-run tonight.

About two hours for honest fixture diffs, then one to two hours for the gate. A failed gate ends the morning with the diff and "no bank." A passed gate is about two more hours and a handful of unpriced mechanisms. Fifteen to twenty priced levers is what skipping the gate produces.

## Top risks

1. Max-effort Opus clears the effort levers, and a mean near 65% hides a swapped failure family.
2. A cheaper proxy fills the bank with misses the platform model does not make.
3. Clip, snippet, spill cut, page size, and omitted reactions are invented, so the lever is the CLI.
4. The subagent frame, the parent-facing final message, and dropped cheat-runs each change the measured habit.
5. Small-n rates, early winners, and multi-trap probes get written down as planning prices.

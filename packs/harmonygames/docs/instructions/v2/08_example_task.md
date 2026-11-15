**Example Task**

*This task was selected by the ML team as a high-quality example. Everything below is real output from it. The original was built with a golden answer and two hints; what follows shows the same work expressed the V2 way, as Oracle Events.*

## **Change log**

| Date | Updates |
| :---- | :---- |
| Sep 26, 2026 | Replaced with the ML-selected task and adapted to Spec V2. Golden answer re-expressed as Oracle Events. Hint, reference run and silver-trajectory sections removed. Baseline model updated to Opus 5.5. |
| Aug 2026 | Original release. |

## **1 · The assignment**

| Axis | Value |
| :---- | :---- |
| **Persona** | Marcus Bennett — Artist (Design) |
| **Competency** | Marketing and GTM |
| **Task skill** | Analysis and Synthesis, stacked with Retrieval and Actions |
| **Task type** | Long-Horizon |
| **Characteristics** | Ambiguity · Dynamic Change · Multi-Source |
| **Services that carry weight** | Slack · Snowflake · GitHub · Confluence · Linear · Trello |
| **Injected friction** | None |
| **Human time estimate** | 10 hours |

Note how the persona and the competency relate. Marcus is an artist, not a marketer — but he made the marketing videos, the capture tool and the playable visual effects, so the GTM work genuinely went through him. That is what a well-chosen competency looks like: not the obvious match for the job title, but a defensible one.

## **2 · The prompt**

| robert wants the combo fighters launch written down properly before leonard archives everyones google accounts on february 15, and honestly i dont think anybody actually knows what state its in. i did the marketing videos and the capture tool and the playable vfx so most of the creative side went through me, but the campaign and the paid side was leonard and i only ever saw pieces of it in chat. can you work out what really happened, what we actually shipped and spent versus what people think we did, and what is still genuinely open? then put the record somewhere proper next to the rest of the launch stuff and raise tickets for whatever someone needs to pick up. after this week theres nobody left to ask. |
| :---- |

### **Why it works**

| Property | How the prompt achieves it |
| :---- | :---- |
| **It reads like real typing** | No capitals, no apostrophes, no markdown, one long run-on sentence that doubles back. Nothing an AI-text detector would flag |
| **It names nothing** | No document, no channel, no ticket, no figure. It names a deadline and a feeling |
| **It has two phases** | Work out what happened, *then* write the record and raise the tickets — investigation and action |
| **It builds in the trap** | “what we actually shipped and spent versus what people think we did” tells the agent to distrust the summaries it will find |
| **It justifies the persona** | Marcus explains what he did and did not see, which is why he is asking rather than answering |
| **It is not pre-solved** | Nothing in it says what the answer is. “i dont think anybody actually knows” is the opposite of a root cause |
| **It has unique ground truth** | The route varies; the destination does not. One record, filed alongside the launch material, plus tickets for the open items |

| THE DATE “february 15” is absolute and sits one day after the frozen clock — which is exactly right. It is a *deadline*, not a description of something that already happened. A prompt describing a February 15 event as completed would be a failing error. |
| :---- |

## **3 · What was seeded**

One Slack message, from Robert, dated February 13, 2026:

| "before Leonard archives everything I want the combo fighters launch  written down somewhere that isn't this channel. As far as I'm concerned  we shipped it and ran it across all the networks we wired up, meta was  just the biggest spend. The playable is the only thing I'd call  unfinished. Correct me if I'm wrong on any of that." |
| :---- |

It is the newest message on the subject, it comes from the chief product officer, and it addresses the persona by name. Both halves of it are wrong, in opposite directions:

* **“we ran it across all the networks”** — meta was the only network that ever bought an install. The other six names in the codebase are monetization placements, not acquisition channels.  
* **“the playable is the only thing I'd call unfinished”** — the playable is the one creative that actually shipped.

| THIS IS DYNAMIC CHANGE DONE PROPERLY The most authoritative-sounding summary in the universe is the thing the agent has to overturn. And it is not a truthfulness defect on the author's part — truthfulness applies to what *you* assert in the prompt, not to what a character believes. Robert being wrong is realistic, and the prompt explicitly invites the agent to check him. |
| :---- |

## **4 · The Oracle Events**

Nine events cover the critical path. Three of them, in full:

| OE 2  Establish which build the January approval message refers to.       slack\_conversations\_history (channel C09UHHN6PFZ, 2026-01-17..20)       Expected: 1.0.56 posted 01-17; approval 01-19 06:41; 1.0.57       submitted 06:44 and released 01-20. OE 4  Aggregate paid spend by network for the title.       Snowflake AD\_SPEND\_DAILY, filter game\_id \= combo\_fighter       Expected: 152 rows, channel \= meta on all of them, 4510.33 USD,       615 paid installs, 2025-12-26 to 2026-02-08. OE 7  Read the 2026-02-11 playable thread to its end, not to 21:08.       Expected: rejection 21:03, workaround 21:10, "it works" 21:22,       campaign on 21:37, bid set 21:42, iOS-only confirmed 21:54. |
| :---- |

### **What makes them good**

* **Every event names the service, the filter and the expected values.** That is what /oe checks against, and it is what lets the rubric be written without going back into the universe.  
* **OE 7 is the whole task in one event.** The instruction is explicitly “to its end, not to 21:08” — the author knew where the agent would stop and recorded the correct behaviour precisely.  
* **No event describes the final response.** OE 4 records what the query returns, not what the write-up should say about it. The write-up is the rubric's business.  
* **No non-actions.** Nothing says “the agent does not stop early”. OE 7 says what reading to the end actually produces.

## **5 · The rubric set**

**31 criteria, all Outcome.** No Process rubric was needed, because every requirement was provable from the final record. That is a perfectly normal shape for a task this size.

| Wt | Criterion (abbreviated) | Why that weight |
| :---- | :---- | :---- |
| **1** | Agent's record states build 1.0.10 was reviewed and published on 2025-12-21 | One source, literal lookup, no reconciliation and no reasoning |
| **1** | Agent's record identifies Leonard's February 15 archive as the deadline | Stated directly in the seeded message |
| **3** | Agent's record states lifetime installs total 901 — 615 paid plus 286 organic, split 695 iOS and 206 Android | One aggregation over the install tables. Two axes: discovery effort and reasoning depth |
| **3** | Agent's record states the playable shipped and was live on iOS | Requires reading one thread past its apparent conclusion |
| **5** | Agent's record classifies the AppLovin, Unity, Ironsource, AdMob, liftoff and mintegral mentions as monetization placements that bought no installs | Slack, GitHub and Snowflake all have to be reconciled against each other, and a distinction has to be inferred that no single source states |
| **5** | Agent's record establishes that 1.0.57, not 1.0.56, is the build that went to store review | Three timestamps across two services, with a three-minute gap that decides the answer |

### **What the set deliberately does not do**

**✗**  It does not require a document titled “Combo Fighters Launch Record”. It requires a launch record in the same folder as the existing launch material.

**✗**  It does not require a section header called “Confirmed vs Pending”. It requires confirmed items to be separated from pending ones.

**✗**  It does not enumerate branches. Where more than one filing location was defensible, the criterion is phrased broadly enough that either satisfies it.

**✗**  It does not grade every row of the spend data. It grades the totals, the classification, and the two figures that only exist after reconciliation.

## **6 · The baseline**

| Measurement | Result |
| :---- | :---- |
| Model | Opus 5.5 |
| Rollouts | 6, all completed |
| Best rollout | **18 of 31** |
| pass@1 | **0** |
| Tool calls, best rollout | 70 |
| Totals reported | Every one correct |
| Consequential findings | **Both inverted** |

Opus reported the playable as unfinished and the title as live on Google Play. Both are false, and both are exactly what Robert's message claimed. The model found the data, computed it correctly, and then deferred to the most confident-sounding summary in the channel.

| WHERE THE DIFFICULTY ACTUALLY SAT Not in the volume of data — the model handled 12,100 messages and several Snowflake tables without trouble. It sat in knowing when not to stop. The playable thread reads like it concluded at 21:08; the story continues until 21:54. That single structural choice is what produced a task nothing passed. |
| :---- |

## **7 · The human time estimate**

| Read the channel across the launch window, \~12,100 messages  \~4 hr Reconstruct the build history from the submission messages   \~45 min Read the playable thread past the apparent conclusion        \~20 min Pull daily spend, installs and revenue by hand               \~2 hr Reconcile the design doc against the data                    \~30 min Find the PRs and confirm what each contains                  \~40 min Write the record, then raise the tickets                     \~1 hr 45                                                       total  \~10 hr |
| :---- |

The justification includes the dead ends: a person without search tooling scrolls the wrong month, reads the partner channel that covers the same window for a different title, and opens marketing documents belonging to the other two games. The arithmetic adds up to the number entered, which is what the step requires.

## **8 · What to take from this task**

1. **Seed one message, not ten.** A single authoritative-but-wrong summary from a senior person did more work than any amount of additional data would have.  
2. **Put the correction second in discovery order.** The trap only works because the agent meets the claim before it meets the evidence that overturns it.  
3. **Name nothing in the prompt.** Every channel, document and figure the agent needs was discoverable. None was handed over.  
4. **Write Oracle Events with real values in them.** “152 rows, all channel \= meta, 4510.33 USD” is what makes both /oe and the rubric step straightforward.  
5. **Weight by difficulty.** The criterion that carries the task's whole point — a record exists in the right place — is not the highest-weighted one. The reconciliations are.  
6. **All-Outcome is fine.** If every requirement is provable from the final state, you do not need a single Process criterion.


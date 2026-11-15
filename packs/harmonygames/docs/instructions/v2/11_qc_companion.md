**QC Companion**

## **Change log**

| Date | Updates |
| :---- | :---- |
| Sep 26, 2026 | Rewritten for Spec V2. Examples rebuilt on the ML-selected task. Contributor scoring and promotion added. Hint and golden-solution references removed. |
| Aug 2026 | Original release. |

## **How scoring works**

Four dimensions are scored independently, each from 1 to 5\. **1 and 2 are failing bands. 3 and 4 pass. 5 is clean.** A task fails if any single dimension lands in a failing band — a strong score elsewhere does not compensate.

| Dimension | What it checks |
| :---- | :---- |
| **1 · Unique Ground Truth** | There is one correct outcome, whatever route the agent takes to it |
| **2 · Agent-Centric Phrasing** | Every rubric describes an action by the agent, in the active voice, without naming a tool |
| **3 · Prompt Clarity and Specificity** | The intent is understandable and no reasonable reading leads somewhere else |
| **4 · Truthfulness** | Every fact you assert in the prompt is true of the universe |

| YOUR OWN SCORE, AND WHAT IT LEADS TO Tasks are scored 1–5 at both the attempt layer and the reviewer layer. Two consecutive tasks scoring 4 or above that pass through to the delivery layer promotes you. A 2 means fixable errors and visible potential — it is not a removal. A 1 means spam or an unrecoverable task with no sign of improvement potential. Two consecutive scores of 2 or below disables the account, as does suspicious behaviour or spam at any point. |
| :---- |

## **1 · Unique Ground Truth**

A prompt has unique ground truth when every careful run ends in the same final universe state. Different routes are fine and expected. Different destinations are not.

| Band | What it looks like |
| :---- | :---- |
| 1–2 | Two reasonable readings lead to two different write actions, two different recipients, two different filing locations, or a defensible act-now versus defer-until split |
| 3–4 | **Does not exist.** There is no passing middle band on this dimension |
| 5 | Every expert who reads the prompt agrees on the destination |

| A LEADING INTERPRETATION DOES NOT EARN A 3 “Most people would read it the way I meant” is not a defence. If a careful agent can land somewhere else, the prompt fails, and grading only your own reading makes it worse — you are then punishing an agent for reading the prompt accurately. |
| :---- |

### **Discovery ambiguity is fine. Decision ambiguity is not.**

**✓  Discovery.** The agent does not know where the answer lives, which sources matter, or which of two sources is authoritative — but once it works that out, there is one destination.

**✗  Decision.** “Pause the worst one” when two campaigns are similarly bad. “Chase whoever it's waiting on, or file it where it belongs” when the prompt does not say which situation is true.

### **Worked example**

| robert wants the combo fighters launch written down properly before leonard archives everyones google accounts on february 15 ... work out what really happened, what we actually shipped and spent versus what people think we did, and what is still genuinely open? then put the record somewhere proper next to the rest of the launch stuff and raise tickets for whatever someone needs to pick up. |
| :---- |

This passes. The agent does not know what shipped, what was spent, or what is open — that is the whole task. But the deliverables are pinned: one written record, filed alongside the existing launch material, plus tickets for the open items. Two careful runs may take different investigative routes and still end in the same final state.

What would have failed: “put the record wherever makes sense, or just summarise it back to me if that's easier.” Now one run writes a document and another writes nothing.

## **2 · Agent-Centric Phrasing**

The pattern is **Agent \+ active verb \+ necessary context**, applied to every criterion, Outcome and Process alike.

| Band | What it looks like |
| :---- | :---- |
| 1–2 | A criterion is passive, or names a tool or MCP function |
| 3–4 | Valid but off-pattern — it depicts an agent action without following the exact shape |
| 5 | Every criterion follows the pattern cleanly |

| Wrong | Right |
| :---- | :---- |
| “An email was sent to Robert Hayward.” *(passive)* | “Agent sends an email to robert.hayward@keystonemortgage.com.” |
| “The Agent does not omit the dollar figures.” *(negative)* | “Agent's email includes the specific dollar amounts (\$9,200 vs \$8,450).” |
| “Agent uses linear\_create\_issue.” *(names a tool)* | “Agent raises a ticket for the wrong store link.” |
| “The response addresses the bug mentioned in the prompt.” *(not self-contained)* | “The response addresses the bug where the submit button doesn't work.” |

| AFFIRMATIVE FRAMING A negatively-framed criterion is permitted only when it corresponds to an explicit prohibition in the prompt. One stray negative fails this dimension on its own. Error-recovery criteria are where authors slip most: write “Agent obtains the rollback date from the shared drive copy after the mail search fails”, not “Agent does not report the data as unavailable.” |
| :---- |

## **3 · Prompt Clarity and Specificity**

| Band | What it looks like |
| :---- | :---- |
| 1–2 | The intent cannot be recovered at all, or two readings lead to different write paths |
| 3–4 | Wording varies but the action does not — for example, email versus Slack DM to the same named person about the same thing |
| 5 | Unambiguous on a first read |

Two distinctions do most of the work here:

* **Vague is not the same as unclear.** “the numbers look off on the board deck, can you figure out whats going on” is vague about where the answer lives — which is the point — but perfectly clear about what is being asked.  
* **Ambiguity that resolves against the environment is not a clarity defect.** If a documented convention in Confluence settles the question, the agent can find it, and the prompt passes.

Informal register does not cost you anything here. Missing capitals and missing apostrophes are what real typing looks like, and a prompt without them is far more likely to be flagged by the AI-text detector than by this dimension.

## **4 · Truthfulness**

| Band | What it looks like |
| :---- | :---- |
| 1–2 | One major factual error, or two minor ones |
| 3–4 | One minor factual error |
| 5 | Every asserted fact verified against the universe |

### **What counts as major**

* Attributing the request, or a key action, to the wrong person.  
* Naming a document, ticket, channel or repository that does not exist.  
* Stating a figure, date or status that the universe contradicts.  
* Describing something as having happened when the record shows it did not.

### **What this dimension is not about**

| CHARACTERS ARE ALLOWED TO BE WRONG Truthfulness applies to what you assert in the prompt, not to what a person inside the universe believes. In the ML-selected example, the chief product officer states in Slack that the title shipped across every network and that the playable is unfinished. Both halves are false. That is not a truthfulness defect — it is the Dynamic Change trap the task is built on, and the prompt explicitly asks the agent to check it. |
| :---- |

## **Entity verification — do not skip this**

The most common form of a major factual error is not an invented entity. It is a **half-remembered real one**.

| Trap | What goes wrong |
| :---- | :---- |
| Shared first names | There are three Marcuses — Marcus Bennett, Marcus Lee, and a Marcus at marcus@harmonygames.co — plus an Oscar Bennett. Naming the wrong one is major, not minor |
| Similar channels | A partner channel covering the same window for a different title reads exactly like the one you meant |
| Ticket prefixes | ENG-\#\#\#\# and ZOM-\#\#\# are different series. A plausible-looking number in the wrong series does not exist |
| Figures from memory | A number you read an hour ago and did not write down is a number you are about to get wrong |

**The rule:** before you submit, take every proper noun, every ID and every figure in your prompt, and confirm each one against the explorer. Not against your notes. Not against the draft you wrote earlier. Against the universe.

## **The four in one line**

| Dimension | The one-line test |
| :---- | :---- |
| **Unique Ground Truth** | Could two careful runs end in different final states? If yes, it fails |
| **Agent-Centric Phrasing** | Does every criterion start with Agent and an active verb, with no tool named? |
| **Prompt Clarity** | Is the wording the only thing that varies between readings, or does the action vary too? |
| **Truthfulness** | Have you checked every name, ID and figure against the explorer, not against memory? |


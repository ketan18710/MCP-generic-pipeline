# Lever supply census (base universe, per persona)

A lever can be reused across tasks only if the base universe already holds natural instances of the record genre it
plants, in the persona's own view: QC rejects a record type with no base precedent, and a plant with no natural
company stands out to a run as well. This file counts that natural supply for every lever in `docs/BANK.md` §2 (L1–L8)
and the screen and deferred candidates in `difficulty_council_2026-11-07/SHORTLIST.md` §3 and §6, per persona, on the
loaded universe `hg_2025_10_01` (clock 2025-10-01). It is the capacity check of `AGENTS.md` §8 made concrete: how many
real hiding slots each persona has, lever by lever.

Rerun: `python3 docs/lever_mining/scripts/supply_census.py --write` (about 50 seconds; read-only; refreshes only the
generated block below). `--db hg_2026_02_14 --clock 2026-02-14` for the second universe once it is loaded
(`tools/localdb.py status` on 2026-11-07 shows only 2025-10-01 loaded).

## 1. Findings

1. **The cast is the ceiling, not the levers.** Of the top 40 people by authored volume only 16 are usable personas
   (authored Slack or mail in the 45 days before the clock, and own a Gmail mailbox): Leonard Hayes, Robert, Vincent
   Parker, Arthur Blake, Julia Lawson, Brian Foster, Marcus Bennett, Owen Baker, Douglas, Oliver Brooks, Calvin Price,
   Claire Morgan, Martin Walsh, Frederick Stone, Samuel Turner, Simon Walker. Four more have mailboxes that stop early
   (Victor Barnes 2025-04-15, Thomas 2025-04-25, Oscar Bennett 2025-02-03, Felix 2024-10-13), Rachel has Slack but no
   mailbox, and 14 exist only as calendar owners or attendees. The brief's bar (REPEATABLE = natural supply for 20+
   personas) is therefore out of reach for every mail lever. The verdict table gives the brief's rule over all 40 and a
   cast-scaled verdict over the 16 (REPEATABLE at 12 or more, LIMITED at 4–11, RARE under 4).
2. **Repeatable within the cast:** L1 (deep owner DMs; 15 of 16, 156 distinct DMs), L2 (colleagues on two surfaces;
   15), L3's attendee-side forms (cancellation and update notices "with a note"; 15), L4 at the default definition
   (15), L5 by persona count (15), L6 at 80+ items (13), L7 (16), L8 and S09 (cc'd mail, external cc; 15 each), S05
   (service senders; 15). Supply-only rows S02, S08, D1, X2 and X3 are also there for 12–16.
3. **Rare forms; planting them on most personas would have no precedent in their own mailbox:**
   - S04 decline notes: Leonard Hayes 44, Robert 78, and inactive Victor Barnes 4. Decline mail goes only to the
     organiser, and only Leonard (3,068 events with 3+ attendees) and Robert (4,418) organise at scale.
   - S06 out-of-office replies: Leonard Hayes 35 and Arthur Blake 4.
   - S11 first contact before the year bound: Leonard 21, Robert 5, Arthur 4, Frederick 3.
   - D2 long-lived mail threads: Leonard 13, Arthur 13, Robert 10, Frederick 6.

   So L3 is really two levers: the cancellation or update note is repeatable, while the decline-note and
   out-of-office forms belong to two or three executive mailboxes.
4. **Container budgets are much smaller than persona counts.** All 15 L5 carriers share the same 7 thread-rich
   channels with late replies (`#god-bugs`, `#god-gameart`, `#god-ui-ux`, `#game-design`, `#company-playtest`,
   `#zombie-match3d`, `#god-vfx`). Every task that uses L5 lands in one of those 7, so rotate them (OC-106). L1 has 156
   distinct deep DMs (80 of them deep for both ends), and L4 has 1,455 distinct unnamed docs. Second-language
   containers (X1) number 27: a Turkish cluster (Leonard, Vincent, Julia, Brian, Claire, Simon, `#istanbul_toplasmasi`)
   and a Bulgarian one (Martin Walsh's DM with Victor Barnes, 2,217 messages; DMs with Oscar Bennett and one other).
5. **L4 depends on what counts as a pointer.** At the default (the doc's direct parent folder is neither linked nor
   named in two or more words in the persona's view), 15 of 16 carry 5+ listing-only docs. At the strict bound (no
   ancestor folder named by any title, one-word names included), only Leonard (25), Robert (24), Arthur (28) and
   Frederick (8) do. The truth for a given task sits between the two; check the specific doc's folder chain.
6. **Simon Walker, the persona of tasks 014 and 015, is the thinnest usable persona.** His view holds 5 calendar
   invitation mails, 0 calendar notes, 0 out-of-office replies, 0 listing-only docs, 1 deep DM (Leonard, 3,677 messages) and 1
   late-reply channel (`#game-design`). Task 015's calendar-note family (26 rows) and its unnamed Drive docs were planted
   where his base has no natural instance of either genre. That is the risk this census is meant to catch before a
   design is written.
7. **Capacity.** Every usable persona except Simon (3 clusters), Martin Walsh and Brian Foster (6; their largest
   natural cohort is 74, under L6's 80) reaches the threshold of all 7 priced clusters (C1, C2, C3, C4, C5, C10, C11).
   What separates them is depth and the rare forms of finding 3, so the Hard ranking (G5) sorts on those.

**Top 10 personas for Hard tasks:** Leonard Hayes, Robert, Arthur Blake, Claire Morgan, Vincent Parker, Calvin Price,
Julia Lawson, Marcus Bennett, Frederick Stone, Owen Baker. Leonard Hayes alone carries every rare form (decline notes,
out-of-office, pre-window contact, old threads, Turkish containers, strict listing-only docs). Robert and Arthur carry
four each. Claire, Vincent and Julia add the Turkish keyword cluster. Frederick is thin on L1, L2 and L3 but carries
S11, D2 and strict L4.

## 2. How a persona's view and each slot are defined

- **View** (as `docs/query_library/profile/PROFILE.sql` and OC-14): Slack channels whose `members_json` holds the
  persona's Slack id (member-only; public channels the persona is not in are left out); the persona's own mailbox
  (`gmail_messages.user_email`), inbound = not `SENT` and not from the persona; Drive files the persona owns or is
  named on in `shared_with_emails_json` (domain- or anyone-visible files are counted apart and not used for L4);
  calendar events on the persona's calendar or listing them as attendee; Linear issues they created or are assigned.
- **Addresses are tokenised** (`SVC_0107_EMAIL`, `PERSON_3555_EMAIL`), so "service domain" is the `SVC_` sender token
  plus the DKIM `d=` domain in the stored headers (for example `mail.appcenter.ms`, `email.apple.com`, `github.com`,
  `docs.google.com`). "Automated" is any of: `SVC_` sender, `List-Unsubscribe`, `Auto-Submitted: auto-*`, or
  `Precedence: bulk/list/junk`. "Human" mail is inbound mail that is none of these.
- **Calendar genres** come from notification subjects: `Invitation` / `Updated invitation`, `Canceled event` (and
  `... with note`), `Updated invitation with note`, `Declined` (with a note when the snippet says so), `Accepted` /
  `Tentatively Accepted` with a note. The `gcal` tables hold no attendee comments and no event descriptions, so a note's
  text lives only in the notification mail.
- **Out-of-office**: subject starting `Automatic reply`, `Auto-reply`, `Out of office`. **Bounces**: delivery-status
  subjects. **Drive shares**: `... shared with you`. **Docs comments**: DKIM `docs.google.com` or comment subjects.
- **Unnamed doc**: a doc (Google Doc, Sheet, Slides, PDF, Word, Markdown, text) whose normalised title (lower case,
  extension and `(1)` suffix removed, tokens) never appears as a contiguous token run in any message in view, and whose
  Google file id never appears in a Drive link in view. **Listing-only** adds the folder rule of finding 5.
  Placeholder-tokenised mentions (`[SOURCE_ORG_0001] Pitch Sep 25.pdf` for "Harmony Games Pitch Sep 25") do not match,
  so unnamed counts are upper bounds.
- **Late reply**: a thread reply posted 30, 60 or 90 days after its root. **Thread-rich**: more than 40 threaded roots
  (the bank's own provisional definition, 20%+ of roots threaded and 20+ threaded roots, is in G3 as "bank
  thread-rich").
- **Deep DM**: a 1:1 DM with more than 100 messages, at least 50 of them older than 180 days before the clock (an
  owner-DM line can sit before any natural time bound in the prompt). Bot DMs are excluded.
- **Cross-surface partner (L2)**: a colleague on at least two of a DM with 20 or more messages, 5 or more mails between
  them in the persona's mailbox, and 5 or more Linear issues where one created and the other is assigned.
- **Spelling pairs (L7)**: a joined word whose two halves each occur 30+ times and also occur adjacent (`minigame` /
  `mini game`, `liveops` / `live ops`, `playtest`, `worldmap`, `prelevel`, `megatile`), or diacritic variants of one
  word (`için` / `icin`, `önce` / `once`, `está` / `esta`); both forms 5+ times in view; URLs and addresses stripped.
  The lever needs the pair on the item word itself, so this count says the habit is natural, not that a given item has
  one.
- **Second language (X1)**: Turkish by a stop-word and letter heuristic (`ğ ı ş İ` plus Turkish function words), or
  Cyrillic, Arabic or CJK script; a container counts at 20+ such messages.
- **Cohort (L6)**: the larger of Linear issues the persona created or is assigned in the last 365 days and distinct
  external human correspondents in the last 365 days; carried at 80, where the bank first prices L6.
- **Clusters (G4)**: the bank's habit clusters; S05 is folded into C1 because their correlation is unmeasured
  (SHORTLIST §3 notes). Rows marked `-` are supply only (killed, deferred or not bank levers) and add no cluster.

Thresholds are the census's own choices, one per lever, written in G1's `Carry at` column; change them in `LEVERS` in
the script. All counts are all-time up to the clock unless the definition names a window.

<!-- census:begin -->
_Generated by `scripts/supply_census.py` on `hg_2025_10_01`, clock 2025-10-01, top 40 personas by authored volume (Slack posts + sent mail + Linear issues created). Rerun with `--write` to refresh this block._

Cast: 40 personas counted; 26 have any Slack membership or a mailbox; 20 have a Gmail mailbox; 17 authored Slack or mail in the 45 days before the clock; **16 are usable** (active and with a mailbox): Leonard Hayes, Robert, Vincent Parker, Arthur Blake, Julia Lawson, Brian Foster, Marcus Bennett, Owen Baker, Douglas, Oliver Brooks, Calvin Price, Claire Morgan, Martin Walsh, Frederick Stone, Samuel Turner, Simon Walker.

No Slack membership and no mailbox (every slot 0 except calendar): Benjamin Clark, Michelle Carter, Lucas, Thomas Baker, Matthew Collins, patrick, Olivia, Tim Steudler, Peter Lawson, Josh Dempsey, Nathan, Graham, Cameron, Employee_0024.

### G1. Per-lever verdicts

`Verdict (rule)` applies the brief's rule to the top-40 list: REPEATABLE at 20+ carrying personas, LIMITED at 5-19, RARE under 5. `Verdict (cast)` scales it to the 16 usable personas: REPEATABLE at 75% or more, LIMITED at 25-74%, RARE under 25%. `Distinct containers` counts the different DMs, channels or docs behind the usable carriers' slots: the real reuse budget when many personas share one container.

| Lever | Cluster | Slot definition | Carry at | Carriers (all) | Verdict (rule) | Usable carriers | Verdict (cast) | Distinct containers | Median slots (usable carriers) |
|---|---|---|---|---|---|---|---|---|---|
| L1 | C3 | DMs with >100 msgs, >=50 of them older than 180 d (owner-DM line before the time bound) | 3 | 20 | REPEATABLE | 15/16 | REPEATABLE | 156 | 16 |
| L2 | C5 | colleagues on >=2 surfaces of DM>=20 msgs / mail>=5 / Linear co-issues>=5 | 3 | 17 | LIMITED | 15/16 | REPEATABLE | - | 7 |
| L3 | C1 | calendar notes (cancel/update/decline/accept 'with a note') + OOO replies in mailbox | 10 | 13 | LIMITED | 12/16 | REPEATABLE | per mailbox | 20 |
| L4 | C2 | owned or explicitly shared docs, named in no message in view and under no named folder | 5 | 21 | REPEATABLE | 15/16 | REPEATABLE | 1455 | 48 |
| L4s | C2 | L4 at the strict bound: no ancestor folder named in view by any title or link | 5 | 6 | LIMITED | 4/16 | LIMITED | - | 25 |
| L5 | C4 | member channels with >40 threads and >=5 replies posted 30+ d after their root | 2 | 20 | REPEATABLE | 15/16 | REPEATABLE | 7 | 7 |
| L6 | C11 | largest natural per-item cohort: Linear issues mine (365 d) or external correspondents (365 d) | 80 | 13 | LIMITED | 13/16 | REPEATABLE | per mailbox | 128 |
| L7 | C3 | spelling pairs (joined/spaced or diacritic) with both forms >=5x in view | 10 | 21 | REPEATABLE | 16/16 | REPEATABLE | - | 243 |
| L8 | C10 | inbound human mail with a third party on cc | 10 | 16 | LIMITED | 15/16 | REPEATABLE | per mailbox | 52 |
| L3a | C1 | L3's attendee-side forms only: cancellation or update notices 'with a note' | 5 | 16 | LIMITED | 15/16 | REPEATABLE | per mailbox | 18 |
| S04 | C1 | RSVP decline notes received (only organisers receive them) | 3 | 3 | RARE | 2/16 | RARE | per mailbox | 78 |
| S05 | C1b | service senders with >=20 mails in mailbox (V6 camouflage) | 3 | 18 | LIMITED | 15/16 | REPEATABLE | per mailbox | 7 |
| S06 | C1 | out-of-office auto-replies received | 3 | 2 | RARE | 2/16 | RARE | per mailbox | 35 |
| S02 | - | Slack lists the persona wrote (>=5 list lines) | 10 | 13 | LIMITED | 12/16 | REPEATABLE | - | 73 |
| S08 | - | DMs >100 msgs and >50 KB (D30, killed; supply only) | 1 | 19 | LIMITED | 16/16 | REPEATABLE | - | 9 |
| S09 | C10 | inbound human mail with an external address on cc | 5 | 16 | LIMITED | 15/16 | REPEATABLE | per mailbox | 12 |
| S11 | C3 | external correspondents first seen before the year bound and active in last 120 d | 3 | 4 | RARE | 4/16 | LIMITED | per mailbox | 5 |
| D1 | - | Linear issues (mine) with description >350 chars | 10 | 13 | LIMITED | 13/16 | REPEATABLE | - | 103 |
| D2 | C3 | mail threads >=3 human msgs spanning >=30 d, active in last 180 d | 3 | 4 | RARE | 4/16 | LIMITED | per mailbox | 13 |
| D7 | C1 | bounce notices received | 3 | 9 | LIMITED | 9/16 | LIMITED | per mailbox | 3 |
| X1 | C3 | member containers with >=20 second-language msgs (Turkish or Cyrillic etc.) | 1 | 11 | LIMITED | 7/16 | LIMITED | 27 | 10 |
| X2 | - | visible spreadsheets with 4+ tabs | 10 | 40 | REPEATABLE | 16/16 | REPEATABLE | - | 24 |
| X3 | - | archived channels the persona is in, >=50 msgs | 5 | 20 | REPEATABLE | 15/16 | REPEATABLE | 80 | 36 |

### G2. Matrix: lever x persona (natural slots; `*` = at or over the carry threshold)

| Persona | Usable | Mailbox | L1 | L2 | L3 | L4 | L4s | L5 | L6 | L7 | L8 | L3a | S04 | S05 | S06 | S02 | S08 | S09 | S11 | D1 | D2 | D7 | X1 | X2 | X3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Leonard Hayes | yes | 19668 | 25* | 21* | 93* | 244* | 25* | 7* | 409* | 656* | 1047* | 11* | 44* | 51* | 35* | 566* | 13* | 634* | 21* | 114* | 13* | 28* | 13* | 39* | 77* |
| Robert | yes | 17363 | 20* | 21* | 133* | 127* | 24* | 7* | 364* | 238* | 912* | 54* | 78* | 40* | 1 | 274* | 13* | 403* | 5* | 189* | 10* | 186* | 0 | 35* | 64* |
| Vincent Parker | yes | 1366 | 17* | 13* | 15* | 45* | 3 | 7* | 548* | 314* | 35* | 15* | 0 | 7* | 0 | 376* | 13* | 11* | 1 | 557* | 0 | 2 | 10* | 28* | 46* |
| Arthur Blake | yes | 5134 | 20* | 9* | 24* | 129* | 28* | 7* | 213* | 352* | 879* | 19* | 1 | 25* | 4* | 80* | 12* | 425* | 4* | 162* | 13* | 3* | 0 | 32* | 65* |
| Julia Lawson | yes | 304 | 19* | 10* | 9 | 50* | 1 | 7* | 104* | 388* | 27* | 9* | 0 | 3* | 0 | 73* | 10* | 15* | 0 | 49* | 0 | 3* | 11* | 24* | 44* |
| Brian Foster | yes | 307 | 16* | 8* | 9 | 42* | 2 | 7* | 74 | 365* | 10* | 9* | 0 | 2 | 0 | 124* | 8* | 3 | 0 | 28* | 0 | 1 | 10* | 33* | 34* |
| Marcus Bennett | yes | 4245 | 24* | 8* | 19* | 1182* | 2 | 7* | 101* | 149* | 70* | 19* | 0 | 5* | 0 | 1 | 12* | 12* | 0 | 98* | 0 | 12* | 0 | 23* | 37* |
| Owen Baker | yes | 1444 | 14* | 6* | 20* | 44* | 1 | 7* | 108* | 261* | 40* | 20* | 0 | 3* | 0 | 25* | 9* | 12* | 0 | 134* | 0 | 8* | 0 | 23* | 33* |
| Douglas | yes | 4504 | 12* | 6* | 18* | 47* | 1 | 6* | 81* | 310* | 117* | 18* | 0 | 7* | 0 | 17* | 8* | 83* | 1 | 17* | 1 | 3* | 0 | 24* | 36* |
| Oliver Brooks | yes | 1971 | 14* | 6* | 8 | 44* | 1 | 7* | 156* | 139* | 42* | 8* | 0 | 4* | 0 | 12* | 7* | 11* | 0 | 103* | 1 | 3* | 0 | 22* | 25* |
| Calvin Price | yes | 9856 | 16* | 7* | 28* | 61* | 1 | 7* | 128* | 243* | 44* | 28* | 0 | 8* | 0 | 31* | 9* | 15* | 0 | 132* | 1 | 3* | 0 | 23* | 34* |
| Claire Morgan | yes | 923 | 11* | 5* | 31* | 50* | 1 | 6* | 83* | 128* | 52* | 31* | 0 | 6* | 0 | 2 | 4* | 11* | 0 | 2 | 0 | 0 | 8* | 21* | 22* |
| Martin Walsh | yes | 4618 | 11* | 5* | 18* | 45* | 1 | 7* | 74 | 118* | 67* | 18* | 0 | 7* | 0 | 2 | 4* | 10* | 0 | 24* | 0 | 0 | 3* | 23* | 37* |
| Victor Barnes | no (inactive) | 4370 | 9* | 9* | 24* | 49* | 1 | 7* | 2 | 121* | 56* | 20* | 4* | 7* | 0 | 5 | 4* | 10* | 0 | 7 | 0 | 0 | 1* | 23* | 39* |
| Frederick Stone | yes | 5474 | 4* | 5* | 13* | 48* | 8* | 6* | 192* | 145* | 282* | 13* | 0 | 12* | 0 | 23* | 1* | 170* | 3* | 4 | 6* | 0 | 0 | 23* | 22* |
| Samuel Turner | yes | 4503 | 12* | 6* | 10* | 44* | 1 | 7* | 108* | 202* | 31* | 10* | 0 | 6* | 0 | 11* | 3* | 11* | 0 | 78* | 0 | 0 | 0 | 27* | 23* |
| Felix | no (inactive) | 1631 | 3* | 2 | 3 | 46* | 2 | 2* | 0 | 104* | 5 | 3 | 0 | 2 | 0 | 12* | 1* | 1 | 0 | 2 | 0 | 0 | 4* | 22* | 7* |
| Rachel | no (no mailbox) | 0 | 5* | 1 | 0 | 0 | 0 | 4* | 0 | 76* | 0 | 0 | 0 | 0 | 0 | 1 | 1* | 0 | 0 | 0 | 0 | 0 | 2* | 19* | 9* |
| Oscar Bennett | no (inactive) | 3476 | 3* | 3* | 3 | 31* | 0 | 4* | 0 | 85* | 6 | 3 | 0 | 3* | 0 | 1 | 0 | 0 | 0 | 3 | 0 | 0 | 1* | 20* | 12* |
| Thomas | no (inactive) | 2335 | 7* | 2 | 1 | 45* | 2 | 6* | 3 | 87* | 5 | 1 | 0 | 3* | 0 | 6 | 0 | 1 | 0 | 2 | 1 | 0 | 0 | 25* | 9* |
| Simon Walker | yes | 701 | 1 | 1 | 0 | 0 | 0 | 1 | 1 | 43* | 8 | 0 | 0 | 3* | 0 | 0 | 1* | 8* | 0 | 0 | 0 | 0 | 3* | 20* | 2 |
| Christopher Allen | no (no mailbox) | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 19* | 1 |
| Marcus Lee | no (no mailbox) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 19* | 0 |
| Megan Wilson | no (no mailbox) | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 19* | 0 |
| George Miller | no (no mailbox) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 19* | 0 |
| Victoria Lane | no (no mailbox) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 19* | 0 |

### G3. Raw genre counts per persona

Mail and calendar (mailbox = the persona's own `user_email`; inbound = not SENT and not from the persona):

| Persona | mail in | automated | svc mail | cal invites | cal cancel | cancel+note | update+note | declines | decline+note | accept+note | OOO | OOO internal | bounces | drive shares | docs comments | human in | cc human | cc ext | sent | sent w/ cc | rcpt>=10 | long mail 3k | mail TR | cal events | organised 3+ | cancelled events |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Leonard Hayes | 18040 | 15036 | 13310 | 594 | 44 | 1 | 10 | 115 | 44 | 3 | 35 | 12 | 28 | 70 | 180 | 3004 | 1047 | 634 | 1628 | 879 | 62 | 1075 | 102 | 9241 | 3068 | 870 |
| Robert | 17254 | 14970 | 12937 | 454 | 42 | 17 | 37 | 221 | 78 | 0 | 1 | 0 | 186 | 108 | 250 | 2284 | 912 | 403 | 109 | 58 | 29 | 755 | 1 | 8559 | 4418 | 759 |
| Vincent Parker | 1233 | 1079 | 884 | 234 | 48 | 8 | 7 | 0 | 0 | 0 | 0 | 0 | 2 | 27 | 64 | 154 | 35 | 11 | 132 | 0 | 77 | 31 | 0 | 4796 | 67 | 563 |
| Arthur Blake | 4993 | 3496 | 3098 | 216 | 23 | 7 | 12 | 7 | 1 | 0 | 4 | 0 | 3 | 31 | 12 | 1497 | 879 | 425 | 141 | 44 | 52 | 778 | 2 | 6750 | 237 | 635 |
| Julia Lawson | 293 | 233 | 183 | 65 | 7 | 6 | 3 | 0 | 0 | 0 | 0 | 0 | 3 | 23 | 28 | 60 | 27 | 15 | 11 | 0 | 0 | 23 | 0 | 7292 | 178 | 444 |
| Brian Foster | 305 | 249 | 207 | 77 | 14 | 6 | 3 | 0 | 0 | 0 | 0 | 0 | 1 | 14 | 25 | 56 | 10 | 3 | 2 | 0 | 20 | 0 | 0 | 4433 | 79 | 482 |
| Marcus Bennett | 4244 | 4109 | 3848 | 315 | 65 | 14 | 5 | 0 | 0 | 0 | 0 | 0 | 12 | 9 | 91 | 135 | 70 | 12 | 1 | 0 | 79 | 0 | 0 | 6850 | 100 | 754 |
| Owen Baker | 1444 | 1340 | 1143 | 233 | 52 | 11 | 9 | 0 | 0 | 0 | 0 | 0 | 8 | 8 | 29 | 104 | 40 | 12 | 0 | 0 | 78 | 6 | 0 | 5835 | 14 | 595 |
| Douglas | 4489 | 4228 | 3939 | 213 | 37 | 8 | 10 | 0 | 0 | 0 | 0 | 0 | 3 | 12 | 14 | 261 | 117 | 83 | 14 | 5 | 68 | 97 | 0 | 5430 | 0 | 516 |
| Oliver Brooks | 1971 | 1891 | 1833 | 100 | 25 | 5 | 3 | 0 | 0 | 0 | 0 | 0 | 3 | 7 | 163 | 80 | 42 | 11 | 0 | 0 | 62 | 10 | 0 | 3542 | 41 | 377 |
| Calvin Price | 9845 | 9720 | 9518 | 248 | 45 | 13 | 15 | 0 | 0 | 0 | 0 | 0 | 3 | 9 | 224 | 125 | 44 | 15 | 11 | 0 | 64 | 14 | 0 | 5446 | 0 | 533 |
| Claire Morgan | 916 | 765 | 514 | 291 | 69 | 17 | 14 | 0 | 0 | 0 | 0 | 0 | 0 | 7 | 46 | 151 | 52 | 11 | 7 | 0 | 58 | 4 | 3 | 5960 | 0 | 648 |
| Martin Walsh | 4604 | 4456 | 4273 | 258 | 48 | 11 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 21 | 32 | 148 | 67 | 10 | 14 | 0 | 68 | 0 | 0 | 6473 | 0 | 668 |
| Victor Barnes | 4355 | 4216 | 3853 | 332 | 73 | 10 | 10 | 21 | 4 | 0 | 0 | 0 | 0 | 26 | 58 | 139 | 56 | 10 | 15 | 0 | 46 | 10 | 0 | 5884 | 93 | 680 |
| Frederick Stone | 5362 | 4533 | 4373 | 194 | 30 | 5 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 33 | 38 | 829 | 282 | 170 | 112 | 56 | 44 | 288 | 0 | 2899 | 11 | 269 |
| Samuel Turner | 4503 | 4437 | 4336 | 133 | 31 | 7 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 168 | 66 | 31 | 11 | 0 | 0 | 73 | 0 | 0 | 4692 | 0 | 411 |
| Felix | 1629 | 1607 | 1550 | 67 | 14 | 1 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 22 | 5 | 1 | 2 | 0 | 17 | 2 | 0 | 2041 | 0 | 187 |
| Rachel | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Oscar Bennett | 3476 | 3449 | 3323 | 125 | 34 | 2 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 3 | 27 | 6 | 0 | 0 | 0 | 22 | 0 | 0 | 3606 | 0 | 404 |
| Thomas | 2332 | 2287 | 2221 | 76 | 19 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 1 | 45 | 5 | 1 | 3 | 0 | 40 | 7 | 0 | 2871 | 0 | 286 |
| Simon Walker | 701 | 684 | 665 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 17 | 8 | 8 | 0 | 0 | 3 | 13 | 0 | 10 | 0 | 0 |
| Christopher Allen | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 0 |
| Marcus Lee | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 6 | 0 |
| Megan Wilson | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 0 | 0 |
| George Miller | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Victoria Lane | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Slack (member-only view), Drive, Sheets, Linear:

| Persona | channels | msgs in view | thread-rich >40 | bank thread-rich | late 30d | late 60d | late 90d | DMs >100 | deep DMs | DMs >50KB | mpims | deep mpims | archived member | archived >=50 | TR msgs | TR DMs >=20 | non-Latin msgs | 2nd-lang containers | drive visible | domain-visible | shared in | unnamed | listing-only | listing-only strict | listing-only 180d | listing-only shared | sheets 2+ tabs | sheets 4+ tabs | linear mine | linear 365d | desc>350 | ext corr 365d | lists authored | 'your list' msgs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Leonard Hayes | 281 | 368682 | 33 | 8 | 195 | 51 | 21 | 27 | 25 | 13 | 110 | 18 | 84 | 77 | 4464 | 8 | 51 | 13 | 818 | 70 | 341 | 534 | 244 | 25 | 47 | 99 | 60 | 39 | 328 | 113 | 114 | 409 | 566 | 38 |
| Robert | 211 | 333227 | 30 | 7 | 170 | 48 | 19 | 20 | 20 | 13 | 66 | 12 | 70 | 64 | 7 | 0 | 36 | 0 | 485 | 73 | 388 | 263 | 127 | 24 | 11 | 118 | 51 | 35 | 954 | 303 | 189 | 364 | 274 | 34 |
| Vincent Parker | 140 | 262653 | 29 | 13 | 184 | 48 | 19 | 18 | 17 | 13 | 32 | 5 | 50 | 46 | 15704 | 5 | 39 | 10 | 202 | 74 | 118 | 127 | 45 | 3 | 3 | 42 | 48 | 28 | 944 | 548 | 557 | 3 | 376 | 18 |
| Arthur Blake | 208 | 332674 | 33 | 7 | 179 | 50 | 21 | 20 | 20 | 12 | 72 | 15 | 71 | 65 | 9 | 0 | 44 | 0 | 491 | 62 | 380 | 295 | 129 | 28 | 12 | 127 | 51 | 32 | 763 | 213 | 162 | 157 | 80 | 32 |
| Julia Lawson | 148 | 239484 | 25 | 7 | 184 | 48 | 19 | 20 | 19 | 10 | 52 | 9 | 48 | 44 | 15203 | 5 | 37 | 11 | 161 | 78 | 135 | 80 | 50 | 1 | 2 | 50 | 35 | 24 | 268 | 104 | 49 | 1 | 73 | 16 |
| Brian Foster | 118 | 219199 | 22 | 11 | 177 | 47 | 18 | 17 | 16 | 8 | 27 | 2 | 37 | 34 | 19033 | 4 | 32 | 10 | 146 | 81 | 104 | 86 | 42 | 2 | 2 | 40 | 49 | 33 | 167 | 74 | 28 | 0 | 124 | 13 |
| Marcus Bennett | 114 | 204065 | 24 | 7 | 184 | 48 | 19 | 25 | 24 | 12 | 25 | 3 | 38 | 37 | 1 | 0 | 55 | 0 | 1545 | 90 | 109 | 1217 | 1182 | 2 | 3 | 46 | 33 | 23 | 281 | 101 | 98 | 1 | 1 | 18 |
| Owen Baker | 111 | 194675 | 23 | 8 | 169 | 48 | 19 | 15 | 14 | 9 | 30 | 5 | 34 | 33 | 1 | 0 | 30 | 0 | 110 | 91 | 104 | 66 | 44 | 1 | 2 | 44 | 32 | 23 | 373 | 108 | 134 | 0 | 25 | 17 |
| Douglas | 122 | 191393 | 21 | 9 | 161 | 45 | 21 | 13 | 12 | 8 | 37 | 8 | 36 | 36 | 6 | 0 | 35 | 0 | 113 | 89 | 106 | 67 | 47 | 1 | 2 | 47 | 36 | 24 | 175 | 81 | 17 | 12 | 17 | 10 |
| Oliver Brooks | 98 | 181132 | 21 | 10 | 169 | 48 | 19 | 14 | 14 | 7 | 22 | 3 | 26 | 25 | 6 | 0 | 23 | 0 | 91 | 91 | 85 | 63 | 44 | 1 | 3 | 43 | 31 | 22 | 189 | 156 | 103 | 2 | 12 | 9 |
| Calvin Price | 107 | 193104 | 22 | 6 | 183 | 48 | 19 | 16 | 16 | 9 | 28 | 6 | 35 | 34 | 6 | 0 | 32 | 0 | 132 | 91 | 105 | 89 | 61 | 1 | 2 | 50 | 32 | 23 | 356 | 128 | 132 | 2 | 31 | 14 |
| Claire Morgan | 78 | 153666 | 19 | 5 | 149 | 45 | 17 | 13 | 11 | 4 | 17 | 1 | 23 | 22 | 1717 | 5 | 25 | 8 | 93 | 97 | 92 | 68 | 50 | 1 | 3 | 50 | 30 | 21 | 144 | 83 | 2 | 10 | 2 | 8 |
| Martin Walsh | 93 | 144755 | 23 | 7 | 179 | 47 | 18 | 11 | 11 | 4 | 16 | 0 | 39 | 37 | 1 | 0 | 2412 | 3 | 113 | 91 | 113 | 64 | 45 | 1 | 2 | 45 | 33 | 23 | 204 | 74 | 24 | 1 | 2 | 14 |
| Victor Barnes | 88 | 170302 | 20 | 4 | 168 | 48 | 19 | 9 | 9 | 4 | 16 | 1 | 41 | 39 | 1 | 0 | 2250 | 1 | 120 | 93 | 120 | 67 | 49 | 1 | 2 | 49 | 33 | 23 | 280 | 2 | 7 | 0 | 5 | 12 |
| Frederick Stone | 106 | 162146 | 20 | 4 | 137 | 42 | 18 | 4 | 4 | 1 | 17 | 4 | 24 | 22 | 7 | 0 | 30 | 0 | 204 | 80 | 166 | 104 | 48 | 8 | 8 | 46 | 34 | 23 | 15 | 12 | 4 | 192 | 23 | 19 |
| Samuel Turner | 84 | 170930 | 21 | 7 | 181 | 48 | 19 | 12 | 12 | 3 | 17 | 3 | 23 | 23 | 9 | 0 | 31 | 0 | 96 | 93 | 85 | 70 | 44 | 1 | 2 | 44 | 38 | 27 | 183 | 108 | 78 | 2 | 11 | 11 |
| Felix | 39 | 116277 | 8 | 2 | 89 | 37 | 16 | 3 | 3 | 1 | 2 | 1 | 8 | 7 | 208 | 3 | 6 | 4 | 87 | 96 | 83 | 67 | 46 | 2 | 3 | 42 | 31 | 22 | 26 | 0 | 2 | 0 | 12 | 4 |
| Rachel | 37 | 109082 | 13 | 1 | 113 | 40 | 13 | 5 | 5 | 1 | 4 | 1 | 9 | 9 | 169 | 2 | 14 | 2 | 0 | 123 | 0 | 0 | 0 | 0 | 0 | 0 | 27 | 19 | 14 | 0 | 0 | 0 | 1 | 2 |
| Oscar Bennett | 35 | 128350 | 14 | 1 | 110 | 39 | 13 | 3 | 3 | 0 | 1 | 0 | 12 | 12 | 2 | 0 | 64 | 1 | 53 | 120 | 53 | 40 | 31 | 0 | 0 | 31 | 29 | 20 | 86 | 0 | 3 | 0 | 1 | 6 |
| Thomas | 42 | 128255 | 12 | 2 | 136 | 45 | 18 | 7 | 7 | 0 | 1 | 0 | 10 | 9 | 1 | 0 | 12 | 0 | 104 | 94 | 86 | 81 | 45 | 2 | 3 | 45 | 35 | 25 | 17 | 1 | 2 | 3 | 6 | 8 |
| Simon Walker | 13 | 31449 | 2 | 0 | 17 | 3 | 2 | 1 | 1 | 1 | 6 | 1 | 2 | 2 | 418 | 1 | 0 | 3 | 10 | 118 | 10 | 0 | 0 | 0 | 0 | 0 | 30 | 20 | 0 | 0 | 0 | 1 | 0 | 3 |
| Christopher Allen | 3 | 931 | 1 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 4 | 123 | 4 | 0 | 0 | 0 | 0 | 0 | 27 | 19 | 0 | 0 | 0 | 0 | 3 | 0 |
| Marcus Lee | 1 | 653 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 123 | 0 | 0 | 0 | 0 | 0 | 0 | 27 | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| Megan Wilson | 1 | 358 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 123 | 1 | 1 | 1 | 1 | 0 | 1 | 27 | 19 | 0 | 0 | 0 | 0 | 1 | 0 |
| George Miller | 1 | 653 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 123 | 0 | 0 | 0 | 0 | 0 | 0 | 27 | 19 | 0 | 0 | 0 | 0 | 2 | 0 |
| Victoria Lane | 1 | 358 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 123 | 0 | 0 | 0 | 0 | 0 | 0 | 27 | 19 | 0 | 0 | 0 | 0 | 0 | 0 |

### G4. Capacity per persona (independent clusters it can carry naturally)

Clusters: C1 notification genre (L3, S04, S06, D7; S05's service-domain notice is folded into C1 because its correlation with C1 is unmeasured); C2 Drive listing (L4); C3 search scope and words (L1, L7, S11, D2, X1); C4 thread replies (L5); C5 satisfice (L2); C10 write-time cc (L8, S09); C11 scale (L6). Rows marked `-` (S02, S08, D1, X2, X3) are supply only and add no cluster.

| Persona | Usable | Clusters | Levers carried | Examples |
|---|---|---|---|---|
| Leonard Hayes | yes | 7 | L1, L2, L3, L4, L4s, L5, L6, L7, L8, L3a, S04, S05, S06, S02, S08, S09, S11, D1, D2, D7, X1, X2, X3 | dm_deep: PERSON_3935_SLACK_ID (703); Douglas (825); Robert (24022) / thread_rich: #company-playtest (66 threads, 8 late); #god-vfx (154 threads, 29 late); #game-design (806 threads, 13 late) / unnamed_doc: Harmony Games Pitch Sep 25; (External) Harmony Games FAQ 2025; Harmony Games Pitch - Internal / lang2: dd-product-leads (798 TR, 4 non-Latin); mpdm-leonard.hayes--vincent.parker--julia.lawson--brian.foster-1 (68 TR |
| Robert | yes | 7 | L1, L2, L3, L4, L4s, L5, L6, L7, L8, L3a, S04, S05, S02, S08, S09, S11, D1, D2, D7, X2, X3 | dm_deep: Leonard Hayes (24022); Julia Lawson (9251); Oliver Brooks (1168) / thread_rich: #company-playtest (66 threads, 8 late); #god-vfx (154 threads, 29 late); #game-design (806 threads, 13 late) / unnamed_doc: (External) Harmony Games FAQ 2025; Harmony Games Pitch - Internal; WIP Harmony Games Pitch July 25 / spelling: minigame; harmonygames; liveops / svc_top: mail.appcenter.ms (6580); email.apple.com (1496); goo |
| Vincent Parker | yes | 7 | L1, L2, L3, L4, L5, L6, L7, L8, L3a, S05, S02, S08, S09, D1, X1, X2, X3 | dm_deep: Samuel Turner (1024); Douglas (1238); Calvin Price (1938) / thread_rich: #company-playtest (66 threads, 8 late); #god-vfx (154 threads, 29 late); #game-design (806 threads, 13 late) / unnamed_doc: 4X Game Proposal - ZFALL; 4X Game Proposal_ Crownfall; Weekly Update Oct 24 / lang2: dd-product-leads (798 TR, 4 non-Latin); mpdm-leonard.hayes--vincent.parker--julia.lawson--brian.foster-1 (68 TR, 0 non-Latin); DM |
| Arthur Blake | yes | 7 | L1, L2, L3, L4, L4s, L5, L6, L7, L8, L3a, S05, S06, S02, S08, S09, S11, D1, D2, D7, X2, X3 | dm_deep: Claire Morgan (502); Leonard Hayes (9768); Calvin Price (2591) / thread_rich: #company-playtest (66 threads, 8 late); #god-vfx (154 threads, 29 late); #game-design (806 threads, 13 late) / unnamed_doc: Harmony Games Pitch Sep 25; (External) Harmony Games FAQ 2025; Harmony Games Pitch - Internal / spelling: minigame; coregame; liveops / svc_top: email.apple.com (891); google.com (314); svc_0260_email (158) |
| Julia Lawson | yes | 7 | L1, L2, L4, L5, L6, L7, L8, L3a, S05, S02, S08, S09, D1, D7, X1, X2, X3 | dm_deep: Brian Foster (11174); Claire Morgan (2687); Oliver Brooks (777) / thread_rich: #company-playtest (66 threads, 8 late); #god-vfx (154 threads, 29 late); #game-design (806 threads, 13 late) / unnamed_doc: Weekly Update Oct 24; Company Birthdays.xlsx; Domino Dreams iOS Description.docx / lang2: DM Brian Foster (5252 TR, 0 non-Latin); DM Claire Morgan (1221 TR, 0 non-Latin); dd-product-leads (798 TR, 4 non-Latin |
| Brian Foster | yes | 6 | L1, L2, L4, L5, L7, L8, L3a, S02, S08, D1, X1, X2, X3 | dm_deep: PERSON_6065_SLACK_ID (109); Julia Lawson (11174); Calvin Price (927) / thread_rich: #company-playtest (66 threads, 8 late); #god-vfx (154 threads, 29 late); #game-design (806 threads, 13 late) / unnamed_doc: Weekly Update Oct 24; Company Birthdays.xlsx; Domino Dreams iOS Description.docx / lang2: DM Julia Lawson (5252 TR, 0 non-Latin); dd-product-leads (798 TR, 4 non-Latin); mpdm-leonard.hayes--vincent.parke |
| Marcus Bennett | yes | 7 | L1, L2, L3, L4, L5, L6, L7, L8, L3a, S05, S08, S09, D1, D7, X2, X3 | dm_deep: Owen Baker (887); EMPLOYEE_0032_SLACK_ID (5381); Rachel (606) / thread_rich: #company-playtest (66 threads, 8 late); #god-vfx (154 threads, 29 late); #game-design (806 threads, 13 late) / unnamed_doc: Harmony Games Pitch Sep 25; Weekly Update Oct 24; Company Birthdays.xlsx / spelling: minigame; minigames; prelevel / svc_top: mail.appcenter.ms (3391); pm.mtasv.net (202); figma.com (49) |
| Owen Baker | yes | 7 | L1, L2, L3, L4, L5, L6, L7, L8, L3a, S05, S02, S08, S09, D1, D7, X2, X3 | dm_deep: Marcus Bennett (887); Leonard Hayes (1001); Calvin Price (5755) / thread_rich: #company-playtest (66 threads, 8 late); #god-vfx (154 threads, 29 late); #game-design (806 threads, 13 late) / unnamed_doc: Weekly Update Oct 24; Company Birthdays.xlsx; Domino Dreams iOS Description.docx / spelling: minigame; minigames; esta/está / svc_top: google.com (485); pm.mtasv.net (423); unity3d.com (59) |
| Douglas | yes | 7 | L1, L2, L3, L4, L5, L6, L7, L8, L3a, S05, S02, S08, S09, D1, D7, X2, X3 | dm_deep: Leonard Hayes (825); Vincent Parker (1238); Calvin Price (1929) / thread_rich: #company-playtest (66 threads, 8 late); #game-design (806 threads, 13 late); #zombie-match3d (1209 threads, 29 late) / unnamed_doc: Weekly Update Oct 24; Creative Concepts.docx; Company Birthdays.xlsx / spelling: esta/está; minigame; solo/sólo / svc_top: mail.appcenter.ms (2850); google.com (451); amazon.com (161) |
| Oliver Brooks | yes | 7 | L1, L2, L4, L5, L6, L7, L8, L3a, S05, S02, S08, S09, D1, D7, X2, X3 | dm_deep: Julia Lawson (777); Leonard Hayes (1973); Brian Foster (1366) / thread_rich: #company-playtest (66 threads, 8 late); #god-vfx (154 threads, 29 late); #game-design (806 threads, 13 late) / unnamed_doc: Weekly Update Oct 24; Creative Concepts.docx; Company Birthdays.xlsx / spelling: minigame; minigames; prelevel / svc_top: github.com (661); mail.appcenter.ms (530); google.com (272) |
| Calvin Price | yes | 7 | L1, L2, L3, L4, L5, L6, L7, L8, L3a, S05, S02, S08, S09, D1, D7, X2, X3 | dm_deep: Brian Foster (927); Vincent Parker (1938); Samuel Turner (419) / thread_rich: #company-playtest (66 threads, 8 late); #god-vfx (154 threads, 29 late); #game-design (806 threads, 13 late) / unnamed_doc: Weekly Update Oct 24; Creative Concepts.docx; Company Birthdays.xlsx / spelling: minigame; minigames; esta/está / svc_top: mail.appcenter.ms (6510); github.com (2132); pm.mtasv.net (321) |
| Claire Morgan | yes | 7 | L1, L2, L3, L4, L5, L6, L7, L8, L3a, S05, S08, S09, X1, X2, X3 | dm_deep: Julia Lawson (2687); Arthur Blake (502); EMPLOYEE_0032_SLACK_ID (432) / thread_rich: #company-playtest (66 threads, 8 late); #god-vfx (154 threads, 29 late); #zombie-match3d (1209 threads, 29 late) / unnamed_doc: Weekly Update Oct 24; Company Birthdays.xlsx; Domino Dreams iOS Description.docx / lang2: DM Julia Lawson (1221 TR, 0 non-Latin); DM Rachel (71 TR, 0 non-Latin); DM Vincent Parker (59 TR, 0 non-Lati |
| Martin Walsh | yes | 6 | L1, L2, L3, L4, L5, L7, L8, L3a, S05, S08, S09, D1, X1, X2, X3 | dm_deep: Julia Lawson (1562); Leonard Hayes (401); Marcus Bennett (3400) / thread_rich: #company-playtest (66 threads, 8 late); #god-vfx (154 threads, 29 late); #game-design (806 threads, 13 late) / unnamed_doc: Weekly Update Oct 24; Company Birthdays.xlsx; Domino Dreams iOS Description.docx / lang2: DM Oscar Bennett (0 TR, 44 non-Latin); DM  (0 TR, 99 non-Latin); DM Victor Barnes (0 TR, 2217 non-Latin) / spelling: m |
| Victor Barnes | no | 6 | L1, L2, L3, L4, L5, L7, L8, L3a, S04, S05, S08, S09, X1, X2, X3 | dm_deep: Marcus Bennett (738); Julia Lawson (277); Claire Morgan (1831) / thread_rich: #company-playtest (66 threads, 8 late); #god-vfx (154 threads, 29 late); #game-design (806 threads, 13 late) / unnamed_doc: Weekly Update Oct 24; Company Birthdays.xlsx; Domino Dreams iOS Description.docx / lang2: DM Martin Walsh (0 TR, 2217 non-Latin) / spelling: minigame; minigames; prelevel / svc_top: mail.appcenter.ms (3392); p |
| Frederick Stone | yes | 7 | L1, L2, L3, L4, L4s, L5, L6, L7, L8, L3a, S05, S02, S08, S09, S11, D2, X2, X3 | dm_deep: Victor Barnes (126); Leonard Hayes (4233); Julia Lawson (241) / thread_rich: #company-playtest (66 threads, 8 late); #game-design (806 threads, 13 late); #zombie-match3d (1209 threads, 29 late) / unnamed_doc: Harmony Games Pitch Sep 25; (External) Harmony Games FAQ 2025; Harmony Games Pitch - Internal / spelling: minigame; liveops; minigames / svc_top: mail.appcenter.ms (1870); email.apple.com (1476); suppor |
| Samuel Turner | yes | 7 | L1, L2, L3, L4, L5, L6, L7, L8, L3a, S05, S02, S08, S09, D1, X2, X3 | dm_deep: Calvin Price (419); PERSON_6065_SLACK_ID (369); Oliver Brooks (159) / thread_rich: #company-playtest (66 threads, 8 late); #god-vfx (154 threads, 29 late); #game-design (806 threads, 13 late) / unnamed_doc: Weekly Update Oct 24; Creative Concepts.docx; Company Birthdays.xlsx / spelling: minigame; minigames; liveops / svc_top: mail.appcenter.ms (2959); github.com (911); pm.mtasv.net (184) |
| Felix | no | 3 | L1, L4, L5, L7, S02, S08, X1, X2, X3 | dm_deep: Julia Lawson (141); Douglas (1680); Leonard Hayes (158) / thread_rich: #game-design (806 threads, 13 late); #god-bugs (1258 threads, 60 late) / unnamed_doc: Weekly Update Oct 24; Creative Concepts.docx; Company Birthdays.xlsx / lang2: DM Julia Lawson (76 TR, 0 non-Latin); istanbul_toplasmasi (50 TR, 0 non-Latin); DM Leonard Hayes (43 TR, 0 non-Latin) / spelling: minigame; minigames; wildtile / svc_top: mail. |
| Rachel | no | 2 | L1, L5, L7, S08, X1, X2, X3 | dm_deep: Leonard Hayes (707); Victor Barnes (209); Marcus Bennett (606) / thread_rich: #god-vfx (154 threads, 29 late); #god-gameart (247 threads, 10 late); #god-ui-ux (346 threads, 5 late) / lang2: DM Leonard Hayes (72 TR, 0 non-Latin); DM Claire Morgan (71 TR, 0 non-Latin) / spelling: minigame; minigames; prelevel |
| Oscar Bennett | no | 5 | L1, L2, L4, L5, L7, S05, X1, X2, X3 | dm_deep: Claire Morgan (498); Martin Walsh (134); Marcus Bennett (919) / thread_rich: #god-vfx (154 threads, 29 late); #god-gameart (247 threads, 10 late); #god-ui-ux (346 threads, 5 late) / lang2: DM Martin Walsh (0 TR, 44 non-Latin) / spelling: minigame; minigames; prelevel / svc_top: mail.appcenter.ms (3032); slack.com (163); pm.mtasv.net (68) |
| Thomas | no | 4 | L1, L4, L5, L7, S05, X2, X3 | dm_deep: EMPLOYEE_0032_SLACK_ID (111); Arthur Blake (530); Marcus Bennett (255) / thread_rich: #god-vfx (154 threads, 29 late); #company-playtest (66 threads, 8 late); #game-design (806 threads, 13 late) / unnamed_doc: Weekly Update Oct 24; Creative Concepts.docx; Company Birthdays.xlsx / spelling: minigame; minigames; prelevel / svc_top: mail.appcenter.ms (2106); slack.com (31); pm.mtasv.net (20) |
| Simon Walker | yes | 3 | L7, S05, S08, S09, X1, X2 | dm_deep: Leonard Hayes (3677) / thread_rich: #game-design (806 threads, 13 late) / lang2: mpdm-leonard.hayes--simon.walker--brian.foster-1 (22 TR, 0 non-Latin); istanbul_toplasmasi (50 TR, 0 non-Latin); DM Leonard Hayes (346 TR, 0 non-Latin) / spelling: minigame; minigames; icin/için / svc_top: google.com (514); slack.com (40); metabase.com (32) |
| Christopher Allen | no | 0 | X2 | dm_deep: Leonard Hayes (176) |
| Marcus Lee | no | 0 | X2 |  |
| Megan Wilson | no | 0 | X2 |  |
| George Miller | no | 0 | X2 |  |
| Victoria Lane | no | 0 | X2 |  |

### G5. Hard-capable ranking (usable personas; clusters carried, then depth)

Depth = sum over L1, L2, L3, L4, L5, L7, L8 of min(slots / carry threshold, 3); 21 is the maximum. Extras are the scarce forms a Hard plan can add as further independent options (S04 decline notes, S06 out-of-office, S11 pre-window first contact, D2 old mail threads, X1 second-language containers, L4s strict listing-only docs); the sort is clusters, then depth plus one point per extra.

| Rank | Persona | Clusters | Depth | Extras | Missing clusters | Thin levers (under 2x threshold) |
|---|---|---|---|---|---|---|
| 1 | Leonard Hayes | 7 | 21.0 | S04, S06, S11, D2, X1, L4s | - | - |
| 2 | Robert | 7 | 21.0 | S04, S11, D2, L4s | - | - |
| 3 | Arthur Blake | 7 | 20.4 | S06, S11, D2, L4s | - | - |
| 4 | Claire Morgan | 7 | 19.7 | X1 | - | L2, L6 |
| 5 | Vincent Parker | 7 | 19.5 | X1 | - | L3 |
| 6 | Calvin Price | 7 | 20.1 | - | - | L6 |
| 7 | Julia Lawson | 7 | 18.6 | X1 | - | L6 |
| 8 | Marcus Bennett | 7 | 19.6 | - | - | L3, L6 |
| 9 | Frederick Stone | 7 | 16.3 | S11, D2, L4s | - | L1, L2, L3 |
| 10 | Owen Baker | 7 | 19.0 | - | - | L6 |
| 11 | Douglas | 7 | 18.8 | - | - | L3, L6 |
| 12 | Samuel Turner | 7 | 18.0 | - | - | L3, L6 |
| 13 | Oliver Brooks | 7 | 17.8 | - | - | L6 |
| 14 | Martin Walsh | 6 | 18.5 | X1 | C11 | L2, L3 |
| 15 | Brian Foster | 6 | 16.6 | X1 | C11 | L8 |
| 16 | Simon Walker | 3 | 5.0 | X1 | C11, C2, C4, C5 | - |
<!-- census:end -->

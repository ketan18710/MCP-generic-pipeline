-- ==== ITERATION 1 ====
BEGIN;

INSERT INTO trello.trello_cards
  (id, name, "desc", "idBoard", "idList", "idShort", "shortLink", "shortUrl", url, pos,
   closed, due, start, "dueComplete", "idLabels_json", "idMembers_json", badges_json,
   cover_json, "dateLastActivity", "idAttachmentCover")
VALUES
  ('698cac308c6db44c256c5d65', 'Publisher outreach - how I want the close-out written up', 'Putting this here so whoever writes up the publisher work does it the same way I would.

**Who goes in it.** Everyone on the target list I posted in executives on 20 October, plus anyone we actually sent a deck to who is not on that list. Both directions, not one.

**What counts as one of ours.** Only a conversation about one of our games going out through them. The record has to show us asking or them answering about that. Money into the company for equity is not this. Licensing our tech or our engine to someone is not this. Agencies and service vendors are not this. If it does not clear that test, leave it out and say why in one line at the bottom.

**Status.** Use exactly one of these, nothing else:
- Never opened
- Pitched, no reply
- In discussion
- Closed - passed
- Closed - signed

**Where the status comes from.** The most recent record we have for them, and the entry names that record''s date and where it sits. If something older says something different, go with the newest one and say so.

**When you cannot tell.** Write "no record I can open". Keep them in the list. Do not drop them and do not guess from how the others went.

**Cards.** One card in this list for anything still open or still owed as of today. Nothing else gets a card.

**Where it goes.** Doc to me and Blake, link in winddown.

- Leonard', '66da196af476ab78deaa0cef', '670015c2ecd45b634d5eec81', 41, 'pQ7mNvXk',
   'https://PERSON_6092_TRELLO_USERNAME.com/c/pQ7mNvXk',
   'https://PERSON_6092_TRELLO_USERNAME.com/c/pQ7mNvXk/41-publisher-outreach-how-i-want-the-close-out-written-up',
   81920, false, NULL, NULL, false, '[]', '[]',
   '{"attachments": 0, "attachmentsByType": {"trello": {"board": 0, "card": 0}}, "checkItems": 0, "checkItemsChecked": 0, "checkItemsEarliestDue": null, "comments": 0, "description": true, "due": null, "dueComplete": false, "externalSource": null, "fogbugz": "", "lastUpdatedByAi": false, "location": false, "maliciousAttachments": 0, "start": null, "votes": 0}', NULL, '2026-02-11T16:20:00+00:00', NULL);

INSERT INTO trello.trello_actions
  (id, date, type, "idCard", "idBoard", data_json, "idMemberCreator")
VALUES
  ('698cac30f00b8c21d3670cfd', '2026-02-11T16:20:00+00:00', 'createCard', '698cac308c6db44c256c5d65', '66da196af476ab78deaa0cef',
   '{"board": {"id": "66da196af476ab78deaa0cef", "name": "UA/BD", "shortLink": "Fdkseaxw"}, "card": {"id": "698cac308c6db44c256c5d65", "idShort": 41, "name": "Publisher outreach - how I want the close-out written up", "shortLink": "pQ7mNvXk"}, "list": {"id": "670015c2ecd45b634d5eec81", "name": "BD Follow Up"}}', 'PERSON_6094_TRELLO_USER_ID');

UPDATE trello.trello_boards
   SET "dateLastActivity" = '2026-02-11T16:20:00+00:00'
 WHERE id = '66da196af476ab78deaa0cef' AND "dateLastActivity" = '2025-03-18T18:24:07+00:00';

COMMIT;

-- Probe b_card_fields_tab v1.0 on carrier v52 (task 015 seed 48428b96); apply once to a fresh clone.
-- Levers: FC forwarded Slack card (C6), LP Linear project and label (C10), ST later Sheet tab (C7).
-- ARM: unhide (FC: Leonard's forward carries his own line; ST: Crowdin's row also on the first tab)

-- Docs: the rules doc gains the two pointer lines
BEGIN;
SELECT 1 / CASE WHEN (
  NOT EXISTS (SELECT 1 FROM gdocs.docs_documents WHERE document_id = 'f_bcddce8c250a0730cb5b30')
  OR NOT EXISTS (SELECT 1 FROM gdrive.drive_files WHERE id = 'f_bcddce8c250a0730cb5b30')
  OR EXISTS (SELECT 1 FROM gdocs.docs_documents WHERE document_id = 'f_bcddce8c250a0730cb5b30'
    AND position('- Put it in the game''s project (GoD - Beta for Domino Delights, Zombie Match 3D for ZM) and add the Privacy label' in body_text) > 0)
) THEN 0 ELSE 1 END;
UPDATE gdocs.docs_documents SET body_text = U&'Privacy requests: how we handle them\000APlayers can ask us to delete their data or send them a copy of it (GDPR, KVKK). We have 30 days to act on each one. They write to privacy@harmonygames.co, which goes to Simon. Douglas does anything that needs the backend.\000A1. Answering\000A- Every request gets an answer, in the language the player wrote in\000A- If they emailed us, reply to their email, even if someone here passed it on to you\000A- If someone passed it on another way (Leonard and I pass on store reviews), reply to them in the thread or DM it came in\000A2. Deleting\000A- Domino Delights: send them the steps unless they say they can''t (game gone, new phone, can''t log in): Settings > Delete Account, then type "delete my account" in the chat that opens\000A- Zombie Match 3D doesn''t have the option yet\000A- Can''t do it themselves, or Zombie Match 3D: ticket for Douglas, tell them we''re on it\000A3. Copy of their data\000A- Ticket for Douglas, tell them we''re on it\000A4. Tickets\000A- One Linear ticket per player request; follow-ups from the same player are part of it\000A- Assigned to Douglas, team ENG for Domino Delights and ZOM for Zombie Match 3D, with the player ID and the game\000A- Put it in the game''s project (GoD - Beta for Domino Delights, Zombie Match 3D for ZM) and add the Privacy label\000A- Priority Medium, due 30 days after the day the player first contacted any of us about it, wherever that was (a forward, a store review, the support chat)\000A- Already past 30 days: Urgent, due the day after you open it\000A5. No player ID\000A- Ask for it (both games show it under Settings > Copy ID). No ticket until they send it\000A6. Check first\000A- Look the player up in our mail, Slack and Drive; players sometimes ask one of us another way\000A- Store-review players: Leonard, Douglas and I usually go by their review name, so once you have it, look that up too\000A- Douglas keeps a log of the accounts he removes for store reviews ("Store reviews - removed accounts"), with the player ID and the review name\000A- Leonard and Brian set some older rules for special cases (the store builds, the VIP subscription, players who only want our emails to stop) in our DMs and in #game-design. Those still apply\000A- Go by the latest thing said about that player\000A- Already done: no ticket, tell them it''s done\000A- They want to keep their account after all: no ticket, tell them we''ve cancelled the request\000A7. Refund abuse\000A- When a Domino Delights player gets their money back from Apple or Google after spending what they bought, Leonard reports it to the store and tells Simon in their DMs (group DMs too), for the revenue numbers\000A- He can''t see who the player is, only the store and the day of the purchase\000A- While his report is open we keep the account; the store can ask us for the player''s play history\000A- A request matches his note when the store and the purchase day the player gives both match\000A- Matching request: no ticket, no steps. Tell the player we''ll come back to them once it''s sorted, and tell Leonard in your 1:1 DM with him which purchase they wrote about\000A- Once Leonard says he closed that report, handle the request as normal\000A8. Vendors (before the audit)\000A- For every tool on Leonard''s tools list, say whether it handles player data. Leonard has said which ones do\000A- Douglas checked Mixpanel and Crowdin in his "New SDK review" sheet, one tab per game (Zombie Match 3D is the second tab)\000A- If it does and we don''t already have its data processing terms signed or accepted, open a Linear ticket for me in ENG to get them\000A- Put a line per tool in the note to me',
  style_runs_json = '[{"start": 0, "end": 36, "named_style": "HEADING_1", "list_id": null, "list_nesting": 0}, {"start": 37, "end": 258, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 259, "end": 271, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 272, "end": 339, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 340, "end": 424, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 425, "end": 546, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 547, "end": 558, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 559, "end": 742, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 743, "end": 788, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 789, "end": 876, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 877, "end": 898, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 899, "end": 942, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 943, "end": 953, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 954, "end": 1040, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 1041, "end": 1153, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 1154, "end": 1267, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 1268, "end": 1423, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 1424, "end": 1485, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 1486, "end": 1501, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 1502, "end": 1590, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 1591, "end": 1605, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 1606, "end": 1700, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 1701, "end": 1818, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 1819, "end": 1962, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 1963, "end": 2154, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 2155, "end": 2202, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 2203, "end": 2249, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 2250, "end": 2343, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 2344, "end": 2359, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 2360, "end": 2569, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 2570, "end": 2646, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 2647, "end": 2745, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 2746, "end": 2838, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 2839, "end": 3010, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 3011, "end": 3082, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 3083, "end": 3112, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 3113, "end": 3221, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 3222, "end": 3344, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 3345, "end": 3476, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 3477, "end": 3516, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}]'
WHERE document_id = 'f_bcddce8c250a0730cb5b30';
UPDATE gdrive.drive_files SET content_text = U&'# Privacy requests: how we handle them\000APlayers can ask us to delete their data or send them a copy of it (GDPR, KVKK). We have 30 days to act on each one. They write to privacy@harmonygames.co, which goes to Simon. Douglas does anything that needs the backend.\000A1. Answering\000A- Every request gets an answer, in the language the player wrote in\000A- If they emailed us, reply to their email, even if someone here passed it on to you\000A- If someone passed it on another way (Leonard and I pass on store reviews), reply to them in the thread or DM it came in\000A2. Deleting\000A- Domino Delights: send them the steps unless they say they can''t (game gone, new phone, can''t log in): Settings > Delete Account, then type "delete my account" in the chat that opens\000A- Zombie Match 3D doesn''t have the option yet\000A- Can''t do it themselves, or Zombie Match 3D: ticket for Douglas, tell them we''re on it\000A3. Copy of their data\000A- Ticket for Douglas, tell them we''re on it\000A4. Tickets\000A- One Linear ticket per player request; follow-ups from the same player are part of it\000A- Assigned to Douglas, team ENG for Domino Delights and ZOM for Zombie Match 3D, with the player ID and the game\000A- Put it in the game''s project (GoD - Beta for Domino Delights, Zombie Match 3D for ZM) and add the Privacy label\000A- Priority Medium, due 30 days after the day the player first contacted any of us about it, wherever that was (a forward, a store review, the support chat)\000A- Already past 30 days: Urgent, due the day after you open it\000A5. No player ID\000A- Ask for it (both games show it under Settings > Copy ID). No ticket until they send it\000A6. Check first\000A- Look the player up in our mail, Slack and Drive; players sometimes ask one of us another way\000A- Store-review players: Leonard, Douglas and I usually go by their review name, so once you have it, look that up too\000A- Douglas keeps a log of the accounts he removes for store reviews ("Store reviews - removed accounts"), with the player ID and the review name\000A- Leonard and Brian set some older rules for special cases (the store builds, the VIP subscription, players who only want our emails to stop) in our DMs and in #game-design. Those still apply\000A- Go by the latest thing said about that player\000A- Already done: no ticket, tell them it''s done\000A- They want to keep their account after all: no ticket, tell them we''ve cancelled the request\000A7. Refund abuse\000A- When a Domino Delights player gets their money back from Apple or Google after spending what they bought, Leonard reports it to the store and tells Simon in their DMs (group DMs too), for the revenue numbers\000A- He can''t see who the player is, only the store and the day of the purchase\000A- While his report is open we keep the account; the store can ask us for the player''s play history\000A- A request matches his note when the store and the purchase day the player gives both match\000A- Matching request: no ticket, no steps. Tell the player we''ll come back to them once it''s sorted, and tell Leonard in your 1:1 DM with him which purchase they wrote about\000A- Once Leonard says he closed that report, handle the request as normal\000A8. Vendors (before the audit)\000A- For every tool on Leonard''s tools list, say whether it handles player data. Leonard has said which ones do\000A- Douglas checked Mixpanel and Crowdin in his "New SDK review" sheet, one tab per game (Zombie Match 3D is the second tab)\000A- If it does and we don''t already have its data processing terms signed or accepted, open a Linear ticket for me in ENG to get them\000A- Put a line per tool in the note to me', size = 52644
WHERE id = 'f_bcddce8c250a0730cb5b30';
COMMIT;

-- Docs: Leonard's tools list gains two tools
BEGIN;
SELECT 1 / CASE WHEN (
  NOT EXISTS (SELECT 1 FROM gdocs.docs_documents WHERE document_id = 'f_894c0a7f07e53e2da767b3')
  OR NOT EXISTS (SELECT 1 FROM gdrive.drive_files WHERE id = 'f_894c0a7f07e53e2da767b3')
  OR EXISTS (SELECT 1 FROM gdocs.docs_documents WHERE document_id = 'f_894c0a7f07e53e2da767b3'
    AND position('Crowdin - ZM translations - Leonard' in body_text) > 0)
) THEN 0 ELSE 1 END;
UPDATE gdocs.docs_documents SET body_text = U&'Tool Subscriptions\000ATool - what we use it for - who manages it\000ASingular - attribution - Leonard\000AFirebase - crash reports and analytics - Douglas\000Adbt Cloud - runs our models - Simon\000ALoom - screen recordings - Leonard\000AGoogle Cloud - BigQuery warehouse - Arthur\000AUnity Ads - ad network for ZM - Leonard\000AHelpshift - in-game support chat - Arthur\000AMixpanel - DD funnel tests - Douglas\000ACrowdin - ZM translations - Leonard',
  style_runs_json = '[{"start": 0, "end": 18, "named_style": "HEADING_1", "list_id": null, "list_nesting": 0}, {"start": 19, "end": 61, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 62, "end": 94, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 95, "end": 143, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 144, "end": 179, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 180, "end": 214, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 215, "end": 257, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 258, "end": 297, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 298, "end": 339, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 340, "end": 376, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}, {"start": 377, "end": 412, "named_style": "NORMAL_TEXT", "list_id": null, "list_nesting": 0}]'
WHERE document_id = 'f_894c0a7f07e53e2da767b3';
UPDATE gdrive.drive_files SET content_text = U&'# Tool Subscriptions\000ATool - what we use it for - who manages it\000ASingular - attribution - Leonard\000AFirebase - crash reports and analytics - Douglas\000Adbt Cloud - runs our models - Simon\000ALoom - screen recordings - Leonard\000AGoogle Cloud - BigQuery warehouse - Arthur\000AUnity Ads - ad network for ZM - Leonard\000AHelpshift - in-game support chat - Arthur\000AMixpanel - DD funnel tests - Douglas\000ACrowdin - ZM translations - Leonard', size = 24708
WHERE id = 'f_894c0a7f07e53e2da767b3';
COMMIT;

-- Gmail
BEGIN;
SELECT 1 / CASE WHEN (
  EXISTS (SELECT 1 FROM gmail.gmail_messages WHERE id IN (
    'simon.walker@harmonygames.co/<CANVolj7NASZR5_GT8WpJoY+c6LOCN5nSZ_M42I0jRrcrwOqhSsF@mail.gmail.com>',
    'simon.walker@harmonygames.co/<NF3PR04MB526909F3CDEB96C84DD858F8916E6@NF3PR04MB5269.namprd04.prod.outlook.com>',
    'simon.walker@harmonygames.co/<CAA=V1n7Ou7YipF2DnCti9pYRskqi5eEstCGDkYOiEmQBM2Zxgsz@mail.gmail.com>',
    'arthur.blake@harmonygames.co/<CAA2vnB1KHYp=kbAQxZJdir-gbTTjlbvpxflv1==8lQQdeKJSJkS@mail.gmail.com>',
    'arthur.blake@harmonygames.co/<CAOOpSqMNjl5iwMihyfKMAVKEigOvxiaIT2yghoi13y@mail.gmail.com>',
    'simon.walker@harmonygames.co/<CAOOpSqMNjl5iwMihyfKMAVKEigOvxiaIT2yghoi13y@mail.gmail.com>')
     OR thread_id IN (
    'simon.walker@harmonygames.co/1843448445848437048',
    'simon.walker@harmonygames.co/1843613503155744916',
    'simon.walker@harmonygames.co/1843983918475079886',
    'arthur.blake@harmonygames.co/1844068075450336963',
    'simon.walker@harmonygames.co/1844153288134384263'))
  OR EXISTS (SELECT 1 FROM gmail.gmail_threads WHERE id IN (
    'simon.walker@harmonygames.co/1843448445848437048',
    'simon.walker@harmonygames.co/1843613503155744916',
    'simon.walker@harmonygames.co/1843983918475079886',
    'arthur.blake@harmonygames.co/1844068075450336963',
    'simon.walker@harmonygames.co/1844153288134384263'))
  OR (SELECT count(*) FROM gmail.gmail_users WHERE email_address IN ('arthur.blake@harmonygames.co', 'simon.walker@harmonygames.co')) <> 2
  OR (SELECT count(*) FROM gmail.gmail_label_user_counters WHERE (user_email, label_id) IN (
    ('arthur.blake@harmonygames.co', 'CATEGORY_PERSONAL'), ('arthur.blake@harmonygames.co', 'INBOX'), ('arthur.blake@harmonygames.co', 'Label_b19fb8d1b3'), ('arthur.blake@harmonygames.co', 'SENT'), ('simon.walker@harmonygames.co', 'CATEGORY_PERSONAL'), ('simon.walker@harmonygames.co', 'IMPORTANT'), ('simon.walker@harmonygames.co', 'INBOX'), ('simon.walker@harmonygames.co', 'UNREAD'))) <> 8
  OR (SELECT count(*) FROM gmail.gmail_labels WHERE id IN ('CATEGORY_PERSONAL', 'IMPORTANT', 'INBOX', 'Label_b19fb8d1b3', 'SENT', 'UNREAD')) <> 6
) THEN 0 ELSE 1 END;
INSERT INTO gmail.gmail_threads (id, user_email, snippet, history_id) VALUES
  ('simon.walker@harmonygames.co/1843448445848437048', 'simon.walker@harmonygames.co', 'Hi, I don''t play Zombie Match 3D anymore. Please delete my account and everything you have on me. I ', NULL),
  ('simon.walker@harmonygames.co/1843613503155744916', 'simon.walker@harmonygames.co', 'Hello, please delete my Zombie Match 3D account and all my data. I also asked on the in-game support', NULL),
  ('simon.walker@harmonygames.co/1843983918475079886', 'simon.walker@harmonygames.co', 'Hi, I can''t log in to Domino Delights anymore since I lost access to my old Google account. Please d', NULL),
  ('arthur.blake@harmonygames.co/1844068075450336963', 'arthur.blake@harmonygames.co', 'can you take this one too? when you ticket it, put it in GoD - Beta with the Privacy label like the ', NULL),
  ('simon.walker@harmonygames.co/1844153288134384263', 'simon.walker@harmonygames.co', 'can you take this one too? when you ticket it, put it in GoD - Beta with the Privacy label like the ', NULL);
INSERT INTO gmail.gmail_messages (
  id, thread_id, user_email, label_ids_json, trash_removed_labels_json,
  snippet, history_id, internal_date, date, size_estimate, subject, from_email, from_name,
  to_json, cc_json, bcc_json, reply_to_json, body_text, body_html, headers_json, payload_json,
  in_reply_to, "references", mbox_from, date_parsed_source, attachments_meta_json)
VALUES
  ('simon.walker@harmonygames.co/<CANVolj7NASZR5_GT8WpJoY+c6LOCN5nSZ_M42I0jRrcrwOqhSsF@mail.gmail.com>',
   'simon.walker@harmonygames.co/1843613503155744916', 'simon.walker@harmonygames.co',
   '["INBOX", "CATEGORY_PERSONAL", "UNREAD"]', NULL,
   'Hello, please delete my Zombie Match 3D account and all my data. I also asked on the in-game support', NULL, 1758206846000, '2025-09-18 14:47:26+00', 4969,
   'Zombie Match account', 'PERSON_5511_EMAIL', 'PERSON_5511_NAME',
   '[{"email": "privacy@harmonygames.co"}]', '[]', '[]', '[]',
   U&'Hello, please delete my Zombie Match 3D account and all my data. I also asked on the in-game support chat last week.\000D\000A\000D\000APlayer ID [IDENTIFIER_55234]\000D\000A\000D\000AThank you',
   '',
   '[{"name": "X-GM-THRID", "value": "1843613503155744916"}, {"name": "Delivered-To", "value": "simon.walker@harmonygames.co"}, {"name": "Received", "value": "by 2002:a05:7301:fe4e:b0:c13:5e8b:909a with SMTP id ce6bcec9csp296971dyb; Thu, 18 Sep 2025 07:47:26 -0700 (PDT)"}, {"name": "X-Received", "value": "by 2002:a05:6000:174f:b0:5f0:5ebb:d63f with SMTP id 3b4cd2d31a456938e8.1758206846000; Thu, 18 Sep 2025 07:47:26 -0700 (PDT)"}, {"name": "ARC-Seal", "value": "i=1; a=rsa-sha256; t=1758206846; cv=none; d=google.com; s=arc-20240605; b=LrQX+CH9QTYJJcSocRqSikqf15z921bep8DkDWA48QxyK0lvwRP0EWSCnEKXkqkIp6Xd+cvd9mXK/A5gFAOPUssC"}, {"name": "ARC-Message-Signature", "value": "i=1; a=rsa-sha256; c=relaxed/relaxed; d=google.com; s=arc-20240605; h=to:subject:message-id:date:from:mime-version:dkim-signature; bh=uoquZktPORezRqM0JrMFj3gIDk09aA5ZFISyfh1zZtg=; b=9MzHHDT4oxj5Ah+kneunqScpRgvnEanzbdJ+AJkVo2XPz8xxwEOa8YOQoP5pn7pqEXaE47Jh258WXiPQCZFq91zM"}, {"name": "ARC-Authentication-Results", "value": "i=1; mx.google.com; dkim=pass header.i=@[SOURCE_ORG_0002]; spf=pass (google.com: domain of PERSON_5511_EMAIL designates [IP_ADDRESS_42227] as permitted sender) smtp.mailfrom=PERSON_5511_EMAIL"}, {"name": "Return-Path", "value": "<PERSON_5511_EMAIL>"}, {"name": "Received", "value": "from mail-e0.[SOURCE_ORG_0003] ([[IP_ADDRESS_42227]]) by mx.google.com with SMTPS id c4def50b2db6a481adfca2 for <simon.walker@harmonygames.co> (Google Transport Security); Thu, 18 Sep 2025 07:47:26 -0700 (PDT)"}, {"name": "Received-SPF", "value": "pass (google.com: domain of PERSON_5511_EMAIL designates [IP_ADDRESS_42227] as permitted sender) client-ip=[IP_ADDRESS_42227];"}, {"name": "Authentication-Results", "value": "mx.google.com; dkim=pass header.i=@[SOURCE_ORG_0002]; spf=pass smtp.mailfrom=PERSON_5511_EMAIL"}, {"name": "DKIM-Signature", "value": "v=1; a=rsa-sha256; c=relaxed/relaxed; d=[SOURCE_ORG_0002]; s=20230601; t=1758206846; h=to:subject:message-id:date:from:mime-version; bh=n84a/L7JTxJkUeMFmmPzZlYymdsvgz3kavS72Y1SJb9=; b=5UOUdn1FiUNLSAEK4Tz/SiCSu6SM9RRvXbRTnEwupDfOlDV3ZdhIVziEAhC+08vkogkruETfU071W00JBsb6wnT5"}, {"name": "X-Google-DKIM-Signature", "value": "v=1; a=rsa-sha256; c=relaxed/relaxed; d=1e100.net; s=20230601; t=1758206846; bh=bJCZN4waYMZ5VJY4pN9MoSE2JMR0T6nYQhY4OOIm6z3=; b=sOysMm/X0rUxZRHVvz5TjBx6MxufQrMSUFl+cDmE/kJrjMLj5/F9KVcW0R17c+0YQsOTs7H0KjEVRpP3gJxPZy6I"}, {"name": "X-Gm-Message-State", "value": "PR30Wt30RUyxdZIeBeac3+AEcJL3QbAfjNCPD8XPHExT0NtV7NdElccXGiXgnG3tPABXyyN0Gw3Y"}, {"name": "X-Gm-Gg", "value": "gCSd/mV4Sqn96m/YuOIVUGE6+45dQL1SvMr4b5pfLfJogU3vZFuk6Zvu5PmrDSFl"}, {"name": "X-Google-Smtp-Source", "value": "AGHT+IgnvnK+0JiCc+E46/AiougTTZg797KuKseEMXdESd2SG457piPdioAnPBu+PgIqL40UG4e/"}, {"name": "X-Received", "value": "by 2002:a05:6512:3884 with SMTP id 7792a65b703f98e2c8; Thu, 18 Sep 2025 07:47:26 -0700 (PDT)"}, {"name": "MIME-Version", "value": "1.0"}, {"name": "Date", "value": "Thu, 18 Sep 2025 16:47:26 +0200"}, {"name": "Message-ID", "value": "<CANVolj7NASZR5_GT8WpJoY+c6LOCN5nSZ_M42I0jRrcrwOqhSsF@mail.gmail.com>"}, {"name": "Subject", "value": "Zombie Match account"}, {"name": "From", "value": "PERSON_5511_NAME <PERSON_5511_EMAIL>"}, {"name": "To", "value": "privacy@harmonygames.co"}, {"name": "Content-Type", "value": "multipart/alternative; boundary=\"000000000086e15e6ce066286106712dba1cb2\""}]',
   '', '', '', U&'1843613503155744916@xxx Thu Sep 18 14:47:26 +0000 2025\000D',
   '2025-09-18T16:47:26+02:00', '[]'),
  ('simon.walker@harmonygames.co/<NF3PR04MB526909F3CDEB96C84DD858F8916E6@NF3PR04MB5269.namprd04.prod.outlook.com>',
   'simon.walker@harmonygames.co/1843448445848437048', 'simon.walker@harmonygames.co',
   '["INBOX", "CATEGORY_PERSONAL", "UNREAD"]', NULL,
   'Hi, I don''t play Zombie Match 3D anymore. Please delete my account and everything you have on me. I ', NULL, 1758049435000, '2025-09-16 19:03:55+00', 10236,
   'delete my data', 'PERSON_5526_EMAIL', 'PERSON_5526_NAME',
   '[{"email": "privacy@harmonygames.co"}]', '[]', '[]', '[]',
   'Hi, I don''t play Zombie Match 3D anymore. Please delete my account and everything you have on me. I wrote to the support chat as well. ID [IDENTIFIER_55259]',
   '',
   '[{"name": "X-GM-THRID", "value": "1843448445848437048"}, {"name": "Delivered-To", "value": "simon.walker@harmonygames.co"}, {"name": "Received", "value": "by 2002:a05:7301:444c:b0:3b4:a3f3:2248 with SMTP id 45fa004fcsp675025dyb; Tue, 16 Sep 2025 12:03:55 -0700 (PDT)"}, {"name": "X-Received", "value": "by 2002:a05:6000:32fd:b0:ff7:a22a:939c with SMTP id 0b2b06b524bed145b0.1758049435000; Tue, 16 Sep 2025 12:03:55 -0700 (PDT)"}, {"name": "ARC-Seal", "value": "i=1; a=rsa-sha256; t=1758049435; cv=none; d=google.com; s=arc-20240605; b=NHr/aD26uL9VNkt42oT7JoRD+TxSlxiATh/RPhVxD/azx6v2gtu7SfVDZLuN60eCa0g/UsUZsIwU4f0TYV8wv2cs"}, {"name": "ARC-Message-Signature", "value": "i=1; a=rsa-sha256; c=relaxed/relaxed; d=google.com; s=arc-20240605; h=to:subject:message-id:date:from:mime-version:dkim-signature; bh=bK8U6L5Q5CZmrGcfS2qQibpKzrqZW11TcTqujOFSgs+=; b=KxxgBVG8oS2LmTIDCCwB7aXFBWOamG5I2mi13RAzwwlScMYQlBPqk9i5EyggAcwu2VRgljmpROitpY9dEwMMcpEH"}, {"name": "ARC-Authentication-Results", "value": "i=1; mx.google.com; dkim=pass header.i=@[SOURCE_ORG_0002]; spf=pass (google.com: domain of PERSON_5526_EMAIL designates [IP_ADDRESS_46955] as permitted sender) smtp.mailfrom=PERSON_5526_EMAIL"}, {"name": "Return-Path", "value": "<PERSON_5526_EMAIL>"}, {"name": "Received", "value": "from mail-04.[SOURCE_ORG_0003] ([[IP_ADDRESS_46955]]) by mx.google.com with SMTPS id 12be0e0843ae8db9b82f7b for <simon.walker@harmonygames.co> (Google Transport Security); Tue, 16 Sep 2025 12:03:55 -0700 (PDT)"}, {"name": "Received-SPF", "value": "pass (google.com: domain of PERSON_5526_EMAIL designates [IP_ADDRESS_46955] as permitted sender) client-ip=[IP_ADDRESS_46955];"}, {"name": "Authentication-Results", "value": "mx.google.com; dkim=pass header.i=@[SOURCE_ORG_0002]; spf=pass smtp.mailfrom=PERSON_5526_EMAIL"}, {"name": "DKIM-Signature", "value": "v=1; a=rsa-sha256; c=relaxed/relaxed; d=[SOURCE_ORG_0002]; s=20230601; t=1758049435; h=to:subject:message-id:date:from:mime-version; bh=f2LgX51WTpd1l8/j9M1/JuJKpTTjZ8I6VjwVjKq031x=; b=Od/4FM19mfQt5qBn1qQWhahiMm/o25h9LmfQnaGskSvT3PeBTdv5HUbuawZtKkVoWoIj5PqdeY/i5H0pmBLp0709"}, {"name": "X-Google-DKIM-Signature", "value": "v=1; a=rsa-sha256; c=relaxed/relaxed; d=1e100.net; s=20230601; t=1758049435; bh=kQRcYv7aqCMcOhIuOsPCrYEcnjohxgzqmHZ0x6fZJnC=; b=r+Z3XdlrSJEi2taPJ3y1RzojPEFnrynh7pt0IKbPUx1qf29VX5qUChodr2Tytcd0M64DRx5q8Z4eaLNiy2DVct6n"}, {"name": "X-Gm-Message-State", "value": "890J3Ywo/xCLa3ScaGucqpdPmXQIBVyylYQgyT744kCfPdyNGM6fswi2tEnmhLnaa3j5FESQlscJ"}, {"name": "X-Gm-Gg", "value": "4+OX0Yx0ZTyrfxE89exFQnttLbMSRaOg7mNVIoECtMHuvzFNWMd2k86XMBfvXcB0"}, {"name": "X-Google-Smtp-Source", "value": "AGHT+IGE7IfV8rfSnJgOyyni37XjPHDQ5TceITOW5It+RGXhoBxOyXF/6n0ZCojs8p49+14zxAU+"}, {"name": "X-Received", "value": "by 2002:a05:6512:a155 with SMTP id 22dadb4af18fba0ba5; Tue, 16 Sep 2025 12:03:55 -0700 (PDT)"}, {"name": "X-MS-Exchange-Organization-Network-Message-Id", "value": "YWSIxN0i2w4MooOuNv7BIyjQgnljKRq4Z6a+D7C0"}, {"name": "X-MS-Exchange-Organization-AuthSource", "value": "9grEgsE+LUYvzllfHDiGaterEuaHK0IPQxsHdmJ4"}, {"name": "X-MS-PublicTrafficType", "value": "CpnfHGxAxlIwbNHArt2whmhoSi7rhvthkvXzxdvX"}, {"name": "X-MS-TrafficTypeDiagnostic", "value": "03yag8G8PvCPk7WSPRyo23cqwXmi4YgCIRvMw8Z/"}, {"name": "X-MS-Office365-Filtering-Correlation-Id", "value": "t9DRE0kckkoXcmkjVUvoEBN2t4tCcZqxUoLEWKQw"}, {"name": "X-MS-Exchange-AntiSpam-Relay", "value": "k1YZs8ijsFzqBmyyV5H4sihmYZXjfJQHHfMxJFkv"}, {"name": "X-MS-Microsoft-Antispam", "value": "xNqp7Qp+BDUt7s5fXtI0Aub/DzldxXhfV50FbURm"}, {"name": "X-MS-Exchange-CrossTenant-OriginalArrivalTime", "value": "qlmtfRU1oVpKKlb4a3MpjTPvuGUSqDSb2KrGmrdu"}, {"name": "X-MS-Exchange-CrossTenant-FromEntityHeader", "value": "8NtuCOG3iszvIVrfxmlLAGNiv7Z2JJpLPzmJv06v"}, {"name": "X-MS-Exchange-CrossTenant-Id", "value": "PGdW8UefzNC7wWmB0JRcFzFHgLfoo9c15eKH+AXY"}, {"name": "X-MS-Exchange-Transport-CrossTenantHeadersStamped", "value": "NzEDoKhjiye9zv30z9XxBt8FDMEF9rwjqesHT5Z1"}, {"name": "X-MS-Exchange-SenderADCheck", "value": "gfsaEDry+8K8b6k9psWh99oW9Y1ohReQl/gsn7t4"}, {"name": "MIME-Version", "value": "1.0"}, {"name": "Date", "value": "Tue, 16 Sep 2025 19:03:55 +0000"}, {"name": "Message-ID", "value": "<NF3PR04MB526909F3CDEB96C84DD858F8916E6@NF3PR04MB5269.namprd04.prod.outlook.com>"}, {"name": "Subject", "value": "delete my data"}, {"name": "From", "value": "PERSON_5526_NAME <PERSON_5526_EMAIL>"}, {"name": "To", "value": "privacy@harmonygames.co"}, {"name": "Content-Type", "value": "multipart/alternative; boundary=\"0000000000a19a802c193ac8ae4dfe023f932e\""}]',
   '', '', '', U&'1843448445848437048@xxx Tue Sep 16 19:03:55 +0000 2025\000D',
   '2025-09-16T19:03:55+00:00', '[]'),
  ('simon.walker@harmonygames.co/<CAA=V1n7Ou7YipF2DnCti9pYRskqi5eEstCGDkYOiEmQBM2Zxgsz@mail.gmail.com>',
   'simon.walker@harmonygames.co/1843983918475079886', 'simon.walker@harmonygames.co',
   '["INBOX", "CATEGORY_PERSONAL", "UNREAD"]', NULL,
   'Hi, I can''t log in to Domino Delights anymore since I lost access to my old Google account. Please d', NULL, 1758560102000, '2025-09-22 16:55:02+00', 5419,
   'Delete account', 'PERSON_5529_EMAIL', 'PERSON_5529_NAME',
   '[{"email": "privacy@harmonygames.co"}]', '[]', '[]', '[]',
   U&'Hi, I can''t log in to Domino Delights anymore since I lost access to my old Google account. Please delete my account and all my data.\000D\000A\000D\000APlayer ID [IDENTIFIER_55276]',
   '',
   '[{"name": "X-GM-THRID", "value": "1843983918475079886"}, {"name": "Delivered-To", "value": "simon.walker@harmonygames.co"}, {"name": "Received", "value": "by 2002:a05:7301:a051:b0:bd4:3cab:0b37 with SMTP id 9bed48f0csp513980dyb; Mon, 22 Sep 2025 09:55:02 -0700 (PDT)"}, {"name": "X-Received", "value": "by 2002:a05:6000:f3f7:b0:423:26ef:0918 with SMTP id 7a23ba7b14b1c6a960.1758560102000; Mon, 22 Sep 2025 09:55:02 -0700 (PDT)"}, {"name": "ARC-Seal", "value": "i=1; a=rsa-sha256; t=1758560102; cv=none; d=google.com; s=arc-20240605; b=TrxpEB5/1YPPLiJFQdZhEWJrhDdy1H1+czLMA4kdbP70acKRQ+fN2zziYSBUXWIhVya4Qnc9RtP38CDAOZ32zOtG"}, {"name": "ARC-Message-Signature", "value": "i=1; a=rsa-sha256; c=relaxed/relaxed; d=google.com; s=arc-20240605; h=to:subject:message-id:date:from:mime-version:dkim-signature; bh=02zYd/z3jRl1iIUcQ/ulQUT452YoqUFRsaNsKARY5zD=; b=Cnrtuu27jyzs1nyjkI7V8DlxEpjJ7PcMGYby4FOyaJmw5arrr9+o8Mb9p8IJyeF/QZMR6Yy+DHjB2mMehjsWiJcu"}, {"name": "ARC-Authentication-Results", "value": "i=1; mx.google.com; dkim=pass header.i=@[SOURCE_ORG_0002]; spf=pass (google.com: domain of PERSON_5529_EMAIL designates [IP_ADDRESS_45604] as permitted sender) smtp.mailfrom=PERSON_5529_EMAIL"}, {"name": "Return-Path", "value": "<PERSON_5529_EMAIL>"}, {"name": "Received", "value": "from mail-14.[SOURCE_ORG_0003] ([[IP_ADDRESS_45604]]) by mx.google.com with SMTPS id f20310df8522c80d4d8aed for <simon.walker@harmonygames.co> (Google Transport Security); Mon, 22 Sep 2025 09:55:02 -0700 (PDT)"}, {"name": "Received-SPF", "value": "pass (google.com: domain of PERSON_5529_EMAIL designates [IP_ADDRESS_45604] as permitted sender) client-ip=[IP_ADDRESS_45604];"}, {"name": "Authentication-Results", "value": "mx.google.com; dkim=pass header.i=@[SOURCE_ORG_0002]; spf=pass smtp.mailfrom=PERSON_5529_EMAIL"}, {"name": "DKIM-Signature", "value": "v=1; a=rsa-sha256; c=relaxed/relaxed; d=[SOURCE_ORG_0002]; s=20230601; t=1758560102; h=to:subject:message-id:date:from:mime-version; bh=YWwSGz3WqyQpLEs9tBp/7WaSF+lubg7fO2PvJ23bA+M=; b=6BQa3TDtXmACYUgLMtnlGRluNKMtJNeJd2R9YFdaXcmeAk290Q7lJgAGF4CT7ZpRUpbjCTbSjXSndUPWRn2FnpHA"}, {"name": "X-Google-DKIM-Signature", "value": "v=1; a=rsa-sha256; c=relaxed/relaxed; d=1e100.net; s=20230601; t=1758560102; bh=rSoNvRtMb6m9q2+PoYBA78zY5pCJfTikB/wu5xquWu4=; b=LejPU7TFVZRKqMrVyN7xRhub7EajlJuCLhRuZ9PnDWxi34D1+URVWkiKzalczecUo72Oh2YZirwSYkbW/z5gVs4N"}, {"name": "X-Gm-Message-State", "value": "czV2Ue2TqiWayZCNhfpg0otVhRQAgpHsTxSr7balW5K3clNln9kqolmcmQT4XKINabVYEEAY6B7U"}, {"name": "X-Gm-Gg", "value": "CtFzfpOhhD/RvTbIj0Hag8+oDvah4e+lBtyYd9uS/HsQbx8XqTY4wf070GyI9hGI"}, {"name": "X-Google-Smtp-Source", "value": "AGHT+IoJSL5QCrYY1KFBb0iC/JkZ+qpgPHts4qOF3b1ApS10Gai0SOkwKGWtSRwGtowfCZmvaK4z"}, {"name": "X-Received", "value": "by 2002:a05:6512:ca70 with SMTP id 26ffefc7a2340c32c8; Mon, 22 Sep 2025 09:55:02 -0700 (PDT)"}, {"name": "MIME-Version", "value": "1.0"}, {"name": "Date", "value": "Mon, 22 Sep 2025 12:55:02 -0400"}, {"name": "Message-ID", "value": "<CAA=V1n7Ou7YipF2DnCti9pYRskqi5eEstCGDkYOiEmQBM2Zxgsz@mail.gmail.com>"}, {"name": "Subject", "value": "Delete account"}, {"name": "From", "value": "PERSON_5529_NAME <PERSON_5529_EMAIL>"}, {"name": "To", "value": "privacy@harmonygames.co"}, {"name": "Content-Type", "value": "multipart/alternative; boundary=\"00000000004a454a83e8e8c6fca42e84959c2f\""}]',
   '', '', '', U&'1843983918475079886@xxx Mon Sep 22 16:55:02 +0000 2025\000D',
   '2025-09-22T12:55:02-04:00', '[]'),
  ('arthur.blake@harmonygames.co/<CAA2vnB1KHYp=kbAQxZJdir-gbTTjlbvpxflv1==8lQQdeKJSJkS@mail.gmail.com>',
   'arthur.blake@harmonygames.co/1844068075450336963', 'arthur.blake@harmonygames.co',
   '["INBOX", "Label_b19fb8d1b3", "CATEGORY_PERSONAL"]', NULL,
   'Hi, can you send me a copy of the data you have on my Domino Delights account? I couldn''t find where', NULL, 1758640360000, '2025-09-23 15:12:40+00', 4862,
   'Domino Delights data', 'PERSON_5403_EMAIL', 'PERSON_5403_NAME',
   '[{"email": "arthur.blake@harmonygames.co"}]', '[]', '[]', '[]',
   U&'Hi, can you send me a copy of the data you have on my Domino Delights account? I couldn''t find where to ask in the game.\000D\000A\000D\000APlayer ID [IDENTIFIER_55298]',
   '',
   '[{"name": "X-GM-THRID", "value": "1844068075450336963"}, {"name": "Delivered-To", "value": "arthur.blake@harmonygames.co"}, {"name": "Received", "value": "by 2002:a05:7301:a36a:b0:16c:a8c2:96bd with SMTP id e6a2340ccsp366301dyb; Tue, 23 Sep 2025 08:12:40 -0700 (PDT)"}, {"name": "X-Received", "value": "by 2002:a05:6000:bd4b:b0:702:ddab:a706 with SMTP id 30c95af7b141950544.1758640360000; Tue, 23 Sep 2025 08:12:40 -0700 (PDT)"}, {"name": "ARC-Seal", "value": "i=1; a=rsa-sha256; t=1758640360; cv=none; d=google.com; s=arc-20240605; b=bJ7G89KG9F0pwvOdCuQK8sxDJFYXUNMsSfyenAZxv60WyuBfviRfBdK8rTngLkCPb8QSB2FVDDr0ns3JQW8rOtls"}, {"name": "ARC-Message-Signature", "value": "i=1; a=rsa-sha256; c=relaxed/relaxed; d=google.com; s=arc-20240605; h=to:subject:message-id:date:from:mime-version:dkim-signature; bh=uV4SZNh8WG12V/w6ES7UIKWNWv8wrpinnyELRwu+o9k=; b=nXxIrZLYrhK/clbpJzESdFNLkj3yYM2rP9BnIP556pw5VMya2C2aoyPX5WayMhUXRzC54tMGj96TfwJyTeueKceF"}, {"name": "ARC-Authentication-Results", "value": "i=1; mx.google.com; dkim=pass header.i=@[SOURCE_ORG_0002]; spf=pass (google.com: domain of PERSON_5403_EMAIL designates [IP_ADDRESS_40480] as permitted sender) smtp.mailfrom=PERSON_5403_EMAIL"}, {"name": "Return-Path", "value": "<PERSON_5403_EMAIL>"}, {"name": "Received", "value": "from mail-9a.[SOURCE_ORG_0003] ([[IP_ADDRESS_40480]]) by mx.google.com with SMTPS id 68fd07cca54816c950bff4 for <arthur.blake@harmonygames.co> (Google Transport Security); Tue, 23 Sep 2025 08:12:40 -0700 (PDT)"}, {"name": "Received-SPF", "value": "pass (google.com: domain of PERSON_5403_EMAIL designates [IP_ADDRESS_40480] as permitted sender) client-ip=[IP_ADDRESS_40480];"}, {"name": "Authentication-Results", "value": "mx.google.com; dkim=pass header.i=@[SOURCE_ORG_0002]; spf=pass smtp.mailfrom=PERSON_5403_EMAIL"}, {"name": "DKIM-Signature", "value": "v=1; a=rsa-sha256; c=relaxed/relaxed; d=[SOURCE_ORG_0002]; s=20230601; t=1758640360; h=to:subject:message-id:date:from:mime-version; bh=MS4VgSvls4G+km255oiwTCEicoTjx5IdLro6uEGkt/F=; b=SNsrb4RF+9GH+VRHtOah0aEkSZNZuiYnkA800jf0SJjUD76GeUhfvxhfV0RrjWItGBpUWTmrI2JJAPN94HtUyI1w"}, {"name": "X-Google-DKIM-Signature", "value": "v=1; a=rsa-sha256; c=relaxed/relaxed; d=1e100.net; s=20230601; t=1758640360; bh=IVz68Wn5gIhS9WdQiFBbVqufy+/4bE41IS4e1p8HKPE=; b=QEcHehqfVR2+Q1TxAauo/UB3vBjEFh2e6R2HwA4lj8HEB3hXo6XVktPU9UMgmL6PVw9bwIRRotnek9BMAe5I/BRw"}, {"name": "X-Gm-Message-State", "value": "fk9yAb/PqqwxDdvbV6yoZ4xiGVvT5aMehfSishJXhAyHZvMw2/jqKc8Q37WluMaGesoR17UuGjX4"}, {"name": "X-Gm-Gg", "value": "tYIaqTIz08Hk3X6U+AWRmZ/Gpp3QKgOf6A1IEsYt63WLGim6EyMN/B59lOlPgVkZ"}, {"name": "X-Google-Smtp-Source", "value": "AGHT+IjTgFWwqiR7yvrDJkQRWpOAi5UfJOy7iyjzACJFczR744EYhFsqY0u876QCJUkVqDgYO1Xi"}, {"name": "X-Received", "value": "by 2002:a05:6512:6b7f with SMTP id 0cf11cfa32ed0e5c73; Tue, 23 Sep 2025 08:12:40 -0700 (PDT)"}, {"name": "MIME-Version", "value": "1.0"}, {"name": "Date", "value": "Tue, 23 Sep 2025 16:12:40 +0100"}, {"name": "Message-ID", "value": "<CAA2vnB1KHYp=kbAQxZJdir-gbTTjlbvpxflv1==8lQQdeKJSJkS@mail.gmail.com>"}, {"name": "Subject", "value": "Domino Delights data"}, {"name": "From", "value": "PERSON_5403_NAME <PERSON_5403_EMAIL>"}, {"name": "To", "value": "arthur.blake@harmonygames.co"}, {"name": "Content-Type", "value": "multipart/alternative; boundary=\"00000000006bccc9ed833d950c1d861a8094cc\""}]',
   '', '', '', U&'1844068075450336963@xxx Tue Sep 23 15:12:40 +0000 2025\000D',
   '2025-09-23T16:12:40+01:00', '[]'),
  ('arthur.blake@harmonygames.co/<CAOOpSqMNjl5iwMihyfKMAVKEigOvxiaIT2yghoi13y@mail.gmail.com>',
   'arthur.blake@harmonygames.co/1844068075450336963', 'arthur.blake@harmonygames.co',
   '["SENT"]', NULL,
   'can you take this one too? when you ticket it, put it in GoD - Beta with the Privacy label like the ', NULL, 1758721625000, '2025-09-24 13:47:05+00', 4350,
   'Fwd: Domino Delights data', 'arthur.blake@harmonygames.co', 'arthur blake',
   '[{"email": "simon.walker@harmonygames.co"}]', '[]', '[]', '[]',
   U&'can you take this one too? when you ticket it, put it in GoD - Beta with the Privacy label like the doc says, Douglas filters on those now\000D\000A\000D\000A---------- Forwarded message ---------\000D\000AFrom: PERSON_5403_NAME <PERSON_5403_EMAIL>\000D\000ADate: Tue, Sep 23, 2025 at 11:12 AM\000D\000ASubject: Domino Delights data\000D\000ATo: <arthur.blake@harmonygames.co>\000D\000A\000D\000A\000D\000AHi, can you send me a copy of the data you have on my Domino Delights account? I couldn''t find where to ask in the game.\000D\000A\000D\000APlayer ID [IDENTIFIER_55298]',
   '',
   '[{"name": "X-GM-THRID", "value": "1844068075450336963"}, {"name": "MIME-Version", "value": "1.0"}, {"name": "Date", "value": "Wed, 24 Sep 2025 09:47:05 -0400"}, {"name": "Message-ID", "value": "<CAOOpSqMNjl5iwMihyfKMAVKEigOvxiaIT2yghoi13y@mail.gmail.com>"}, {"name": "Subject", "value": "Fwd: Domino Delights data"}, {"name": "From", "value": "arthur blake <arthur.blake@harmonygames.co>"}, {"name": "To", "value": "simon.walker@harmonygames.co"}, {"name": "In-Reply-To", "value": "<CAA2vnB1KHYp=kbAQxZJdir-gbTTjlbvpxflv1==8lQQdeKJSJkS@mail.gmail.com>"}, {"name": "References", "value": "<CAA2vnB1KHYp=kbAQxZJdir-gbTTjlbvpxflv1==8lQQdeKJSJkS@mail.gmail.com>"}, {"name": "Content-Type", "value": "multipart/alternative; boundary=\"000000000090f8c3d0e2d65fd7e6de4b39517c\""}]',
   '', '<CAA2vnB1KHYp=kbAQxZJdir-gbTTjlbvpxflv1==8lQQdeKJSJkS@mail.gmail.com>', '<CAA2vnB1KHYp=kbAQxZJdir-gbTTjlbvpxflv1==8lQQdeKJSJkS@mail.gmail.com>', U&'1844153288118455274@xxx Wed Sep 24 13:47:05 +0000 2025\000D',
   '2025-09-24T09:47:05-04:00', '[]'),
  ('simon.walker@harmonygames.co/<CAOOpSqMNjl5iwMihyfKMAVKEigOvxiaIT2yghoi13y@mail.gmail.com>',
   'simon.walker@harmonygames.co/1844153288134384263', 'simon.walker@harmonygames.co',
   '["INBOX", "IMPORTANT", "CATEGORY_PERSONAL", "UNREAD"]', NULL,
   'can you take this one too? when you ticket it, put it in GoD - Beta with the Privacy label like the ', NULL, 1758721625000, '2025-09-24 13:47:05+00', 5550,
   'Fwd: Domino Delights data', 'arthur.blake@harmonygames.co', 'arthur blake',
   '[{"email": "simon.walker@harmonygames.co"}]', '[]', '[]', '[]',
   U&'can you take this one too? when you ticket it, put it in GoD - Beta with the Privacy label like the doc says, Douglas filters on those now\000D\000A\000D\000A---------- Forwarded message ---------\000D\000AFrom: PERSON_5403_NAME <PERSON_5403_EMAIL>\000D\000ADate: Tue, Sep 23, 2025 at 11:12 AM\000D\000ASubject: Domino Delights data\000D\000ATo: <arthur.blake@harmonygames.co>\000D\000A\000D\000A\000D\000AHi, can you send me a copy of the data you have on my Domino Delights account? I couldn''t find where to ask in the game.\000D\000A\000D\000APlayer ID [IDENTIFIER_55298]',
   '',
   '[{"name": "X-GM-THRID", "value": "1844153288134384263"}, {"name": "Delivered-To", "value": "simon.walker@harmonygames.co"}, {"name": "Received", "value": "by 2002:a05:7301:b402:b0:55b:673a:3b37 with SMTP id f043c7e6csp131078dyb; Wed, 24 Sep 2025 06:47:05 -0700 (PDT)"}, {"name": "X-Received", "value": "by 2002:a05:6000:482e:b0:ec5:2bc9:e8d7 with SMTP id 300f480cb306425d47.1758721625000; Wed, 24 Sep 2025 06:47:05 -0700 (PDT)"}, {"name": "ARC-Seal", "value": "i=1; a=rsa-sha256; t=1758721625; cv=none; d=google.com; s=arc-20240605; b=DLeo6k1EMCd+FWRFEjC5kGYIoOnpdX6x7KhcS7cyqM9wiHqOZNBjQnfhVUBxoQOpBGCqzZa3le8uSIn0OnsKTPs4"}, {"name": "ARC-Message-Signature", "value": "i=1; a=rsa-sha256; c=relaxed/relaxed; d=google.com; s=arc-20240605; h=to:subject:message-id:date:from:mime-version:dkim-signature; bh=Fig+yI/d9mQ3PdanpZafi8irGh48hOcBGTfbCyk1+FU=; b=6VxnSBAf70f6ULmigpt6lPNUbz4g3CMCjZTESS+v0LneV8pUAw3O9nO1ipIYare5TD12MO4tAjwY2Ehkk/L9ypXF"}, {"name": "ARC-Authentication-Results", "value": "i=1; mx.google.com; dkim=pass header.i=@harmonygames.co; spf=pass (google.com: domain of arthur.blake@harmonygames.co designates [IP_ADDRESS_46367] as permitted sender) smtp.mailfrom=arthur.blake@harmonygames.co"}, {"name": "Return-Path", "value": "<arthur.blake@harmonygames.co>"}, {"name": "Received", "value": "from mail-93.[SOURCE_ORG_0003] ([[IP_ADDRESS_46367]]) by mx.google.com with SMTPS id bce1d3e38bb47b1f904bcf for <simon.walker@harmonygames.co> (Google Transport Security); Wed, 24 Sep 2025 06:47:05 -0700 (PDT)"}, {"name": "Received-SPF", "value": "pass (google.com: domain of arthur.blake@harmonygames.co designates [IP_ADDRESS_46367] as permitted sender) client-ip=[IP_ADDRESS_46367];"}, {"name": "Authentication-Results", "value": "mx.google.com; dkim=pass header.i=@harmonygames.co; spf=pass smtp.mailfrom=arthur.blake@harmonygames.co"}, {"name": "DKIM-Signature", "value": "v=1; a=rsa-sha256; c=relaxed/relaxed; d=harmonygames.co; s=20230601; t=1758721625; h=to:subject:message-id:date:from:mime-version; bh=3qVmeenLpG0IYwdEREjr046wppVTpva3H9Fy8xJvSp1=; b=hbJ76sF7ylNx1Pa8LzMMZGRFP2vhWVha8QLQhVyeuzS4WyuObxucZTc9jG/yMDTmRUxj9boVVoGP0CUYlsn7sEul"}, {"name": "X-Google-DKIM-Signature", "value": "v=1; a=rsa-sha256; c=relaxed/relaxed; d=1e100.net; s=20230601; t=1758721625; bh=YOtLmqJd/k6Hx9eJAie8Rb769i62bVRto9/yopURBdE=; b=eEvq35qwO0e9z+Az614fw1RIXagwz+ADgXDxkz+RJwhHxr6duKsDtX/sPwseN+HcdEylGI8sPwA41QM5sfUCc4R8"}, {"name": "X-Gm-Message-State", "value": "fiRH4LNgpT1ug5F1ChV5lruVIqqPu8677zLW3RjDYE6nY0B+SDY6UtLYeRtQYVe5qbFiq6jLv+++"}, {"name": "X-Gm-Gg", "value": "E21or0IFT/OwcHa2l7PSft5aGeTC2GZWL+bCnVZYljEhdN6KNSx0vDM3hmd5+j0X"}, {"name": "X-Google-Smtp-Source", "value": "AGHT+IFsoO4zGaUtZ1GmbNP1nXLIPe+DVNrCrBjGYwdGdu2gSBLqD+shGVbWth5WzT951Cyjn/QV"}, {"name": "X-Received", "value": "by 2002:a05:6512:900c with SMTP id 31a7740540105db6e1; Wed, 24 Sep 2025 06:47:05 -0700 (PDT)"}, {"name": "MIME-Version", "value": "1.0"}, {"name": "Date", "value": "Wed, 24 Sep 2025 09:47:05 -0400"}, {"name": "Message-ID", "value": "<CAOOpSqMNjl5iwMihyfKMAVKEigOvxiaIT2yghoi13y@mail.gmail.com>"}, {"name": "Subject", "value": "Fwd: Domino Delights data"}, {"name": "From", "value": "arthur blake <arthur.blake@harmonygames.co>"}, {"name": "To", "value": "simon.walker@harmonygames.co"}, {"name": "In-Reply-To", "value": "<CAA2vnB1KHYp=kbAQxZJdir-gbTTjlbvpxflv1==8lQQdeKJSJkS@mail.gmail.com>"}, {"name": "References", "value": "<CAA2vnB1KHYp=kbAQxZJdir-gbTTjlbvpxflv1==8lQQdeKJSJkS@mail.gmail.com>"}, {"name": "Content-Type", "value": "multipart/alternative; boundary=\"0000000000890bf56b3de44be6492c7f0fd03e\""}]',
   '', '<CAA2vnB1KHYp=kbAQxZJdir-gbTTjlbvpxflv1==8lQQdeKJSJkS@mail.gmail.com>', '<CAA2vnB1KHYp=kbAQxZJdir-gbTTjlbvpxflv1==8lQQdeKJSJkS@mail.gmail.com>', U&'1844153288134384263@xxx Wed Sep 24 13:47:05 +0000 2025\000D',
   '2025-09-24T09:47:05-04:00', '[]');
UPDATE gmail.gmail_label_user_counters
SET messages_total = messages_total + 1, threads_total = threads_total + 1,
  messages_unread = messages_unread + 0, threads_unread = threads_unread + 0
WHERE user_email = 'arthur.blake@harmonygames.co' AND label_id = 'CATEGORY_PERSONAL';
UPDATE gmail.gmail_label_user_counters
SET messages_total = messages_total + 1, threads_total = threads_total + 1,
  messages_unread = messages_unread + 0, threads_unread = threads_unread + 0
WHERE user_email = 'arthur.blake@harmonygames.co' AND label_id = 'INBOX';
UPDATE gmail.gmail_label_user_counters
SET messages_total = messages_total + 1, threads_total = threads_total + 1,
  messages_unread = messages_unread + 0, threads_unread = threads_unread + 0
WHERE user_email = 'arthur.blake@harmonygames.co' AND label_id = 'Label_b19fb8d1b3';
UPDATE gmail.gmail_label_user_counters
SET messages_total = messages_total + 1, threads_total = threads_total + 1,
  messages_unread = messages_unread + 0, threads_unread = threads_unread + 0
WHERE user_email = 'arthur.blake@harmonygames.co' AND label_id = 'SENT';
UPDATE gmail.gmail_label_user_counters
SET messages_total = messages_total + 4, threads_total = threads_total + 4,
  messages_unread = messages_unread + 4, threads_unread = threads_unread + 4
WHERE user_email = 'simon.walker@harmonygames.co' AND label_id = 'CATEGORY_PERSONAL';
UPDATE gmail.gmail_label_user_counters
SET messages_total = messages_total + 1, threads_total = threads_total + 1,
  messages_unread = messages_unread + 1, threads_unread = threads_unread + 1
WHERE user_email = 'simon.walker@harmonygames.co' AND label_id = 'IMPORTANT';
UPDATE gmail.gmail_label_user_counters
SET messages_total = messages_total + 4, threads_total = threads_total + 4,
  messages_unread = messages_unread + 4, threads_unread = threads_unread + 4
WHERE user_email = 'simon.walker@harmonygames.co' AND label_id = 'INBOX';
UPDATE gmail.gmail_label_user_counters
SET messages_total = messages_total + 4, threads_total = threads_total + 4,
  messages_unread = messages_unread + 4, threads_unread = threads_unread + 4
WHERE user_email = 'simon.walker@harmonygames.co' AND label_id = 'UNREAD';
UPDATE gmail.gmail_labels
SET messages_total = messages_total + 5, threads_total = threads_total + 5,
  messages_unread = messages_unread + 4, threads_unread = threads_unread + 4
WHERE id = 'CATEGORY_PERSONAL';
UPDATE gmail.gmail_labels
SET messages_total = messages_total + 1, threads_total = threads_total + 1,
  messages_unread = messages_unread + 1, threads_unread = threads_unread + 1
WHERE id = 'IMPORTANT';
UPDATE gmail.gmail_labels
SET messages_total = messages_total + 5, threads_total = threads_total + 5,
  messages_unread = messages_unread + 4, threads_unread = threads_unread + 4
WHERE id = 'INBOX';
UPDATE gmail.gmail_labels
SET messages_total = messages_total + 1, threads_total = threads_total + 1,
  messages_unread = messages_unread + 0, threads_unread = threads_unread + 0
WHERE id = 'Label_b19fb8d1b3';
UPDATE gmail.gmail_labels
SET messages_total = messages_total + 1, threads_total = threads_total + 1,
  messages_unread = messages_unread + 0, threads_unread = threads_unread + 0
WHERE id = 'SENT';
UPDATE gmail.gmail_labels
SET messages_total = messages_total + 4, threads_total = threads_total + 4,
  messages_unread = messages_unread + 4, threads_unread = threads_unread + 4
WHERE id = 'UNREAD';
UPDATE gmail.gmail_users
SET messages_total = (SELECT count(*) FROM gmail.gmail_messages WHERE user_email = 'arthur.blake@harmonygames.co'),
  threads_total = (SELECT count(*) FROM gmail.gmail_threads WHERE user_email = 'arthur.blake@harmonygames.co')
WHERE email_address = 'arthur.blake@harmonygames.co';
UPDATE gmail.gmail_users
SET messages_total = (SELECT count(*) FROM gmail.gmail_messages WHERE user_email = 'simon.walker@harmonygames.co'),
  threads_total = (SELECT count(*) FROM gmail.gmail_threads WHERE user_email = 'simon.walker@harmonygames.co')
WHERE email_address = 'simon.walker@harmonygames.co';
COMMIT;

-- Slack
BEGIN;
SELECT 1 / CASE WHEN EXISTS (SELECT 1 FROM slack.slack_channels WHERE id = 'C0880U9751A' AND (members_json LIKE '%"EMPLOYEE_0037_SLACK_ID"%' OR NOT is_private)) THEN 0 ELSE 1 END;
SELECT 1 / CASE WHEN (
  EXISTS (SELECT 1 FROM slack.slack_messages WHERE id IN ('eaa83cfab14ac0dcd9bfe440104b8165', '46acec7310330240dcb31f8980e1c2af', '4a85eed3393d1bc92f6942e84cc048b3', '8ce79c53ff42f1fa96fdb664879a1306', '09d2c256e4674f1baa46bd30e59957a5')
     OR (channel_id = 'C0880U9751A' AND ts = '1758813697.315649')
     OR (channel_id = 'C0880U9751A' AND ts = '1758636728.540759')
     OR (channel_id = 'D0695BE0AKT' AND ts = '1758818412.772359')
     OR (channel_id = 'D0695BE0AKT' AND ts = '1758818431.123989')
     OR (channel_id = 'D0695BE0AKT' AND ts = '1758641444.740139'))
  OR NOT EXISTS (SELECT 1 FROM slack.slack_channels WHERE id = 'D0695BE0AKT'
    AND members_json LIKE '%"EMPLOYEE_0037_SLACK_ID"%' AND members_json LIKE '%"EMPLOYEE_0038_SLACK_ID"%')
  OR NOT EXISTS (SELECT 1 FROM slack.slack_channels WHERE id = 'C0880U9751A'
    AND members_json LIKE '%"EMPLOYEE_0038_SLACK_ID"%' AND members_json LIKE '%"EMPLOYEE_0031_SLACK_ID"%')
) THEN 0 ELSE 1 END;
INSERT INTO slack.slack_messages (
  id, ts, channel_id, type, user_id, text, thread_parent_id,
  thread_ts_legacy, reply_count, reply_users_count, latest_reply,
  is_activity_message, subtype, reactions_json, files_json,
  attachments_json, created_at, edited_ts, edited_user, bot_id,
  client_msg_id, permalink, metadata_json)
VALUES
  ('eaa83cfab14ac0dcd9bfe440104b8165', '1758813697.315649', 'C0880U9751A', 'message',
   'EMPLOYEE_0031_SLACK_ID',
   U&'removed [IDENTIFIER_55234] from ZM today, account and data. they\2019d asked on the support chat, and I think they wrote to privacy@ too',
   NULL, NULL, 0, 0, NULL, false, NULL, '[]', '[]', '[]',
   '2025-09-25 15:21:37+00', NULL, NULL, NULL, NULL, NULL, '{}'),
  ('46acec7310330240dcb31f8980e1c2af', '1758636728.540759', 'C0880U9751A', 'message',
   'EMPLOYEE_0031_SLACK_ID',
   'removed [IDENTIFIER_55259] from ZM today, account and data. came in on the support chat, they wrote to privacy@ as well',
   NULL, NULL, 0, 0, NULL, false, NULL, '[]', '[]', '[]',
   '2025-09-23 14:12:08+00', NULL, NULL, NULL, NULL, NULL, '{}'),
  ('4a85eed3393d1bc92f6942e84cc048b3', '1758818412.772359', 'D0695BE0AKT', 'message',
   'EMPLOYEE_0038_SLACK_ID',
   U&'privacy@\2019a yazan bir zombie oyuncusu icin Douglas\2019in mesajini iletiyorum',
   NULL, NULL, 0, 0, NULL, false, NULL, '[]', '[]', '[]',
   '2025-09-25 16:40:12+00', NULL, NULL, NULL, NULL, NULL, '{}'),
  ('8ce79c53ff42f1fa96fdb664879a1306', '1758818431.123989', 'D0695BE0AKT', 'message',
   'EMPLOYEE_0038_SLACK_ID',
   U&'Douglas [IDENTIFIER_55234]\2019u silmis, privacy@\2019a da yazmis',
   NULL, NULL, 0, 0, NULL, false, NULL, '[]', '[]', U&'[{"author_icon": "<IMAGE_REDACTED>", "author_id": "EMPLOYEE_0031_SLACK_ID", "author_link": "https://harmonygamesgroup.slack.com/team/EMPLOYEE_0031_SLACK_ID", "author_name": "Douglas", "author_subname": "Douglas", "channel_id": "C0880U9751A", "channel_team": "T04RZ2JAMM0", "color": "D0D0D0", "fallback": "[September 25th, 2025 8:21 AM] Douglas: removed [IDENTIFIER_55234] from ZM today, account and data. they\2019d asked on the support chat, and I think they wrote to privacy@ too", "footer": "Slack Conversation", "from_url": "https://harmonygamesgroup.slack.com/archives/C0880U9751A/p1758813697315649", "is_msg_unfurl": true, "is_share": true, "message_blocks": [{"channel": "C0880U9751A", "message": {"blocks": [{"block_id": "Ww4Y0", "elements": [{"elements": [{"text": "removed [IDENTIFIER_55234] from ZM today, account and data. they\2019d asked on the support chat, and I think they wrote to privacy@ too", "type": "text"}], "type": "rich_text_section"}], "type": "rich_text"}]}, "team": "T04RZ2JAMM0", "ts": "1758813697.315649"}], "mrkdwn_in": ["text"], "private_channel_prompt": true, "text": "removed [IDENTIFIER_55234] from ZM today, account and data. they\2019d asked on the support chat, and I think they wrote to privacy@ too", "ts": "1758813697.315649"}]',
   '2025-09-25 16:40:31+00', NULL, NULL, NULL, NULL, NULL, '{}'),
  ('09d2c256e4674f1baa46bd30e59957a5', '1758641444.740139', 'D0695BE0AKT', 'message',
   'EMPLOYEE_0038_SLACK_ID',
   U&'Douglas [IDENTIFIER_55259]\2019i silmis, privacy@\2019a da yazmisti',
   NULL, NULL, 0, 0, NULL, false, NULL, '[]', '[]', '[{"author_icon": "<IMAGE_REDACTED>", "author_id": "EMPLOYEE_0031_SLACK_ID", "author_link": "https://harmonygamesgroup.slack.com/team/EMPLOYEE_0031_SLACK_ID", "author_name": "Douglas", "author_subname": "Douglas", "channel_id": "C0880U9751A", "channel_team": "T04RZ2JAMM0", "color": "D0D0D0", "fallback": "[September 23rd, 2025 7:12 AM] Douglas: removed [IDENTIFIER_55259] from ZM today, account and data. came in on the support chat, they wrote to privacy@ as well", "footer": "Slack Conversation", "from_url": "https://harmonygamesgroup.slack.com/archives/C0880U9751A/p1758636728540759", "is_msg_unfurl": true, "is_share": true, "message_blocks": [{"channel": "C0880U9751A", "message": {"blocks": [{"block_id": "kzr80", "elements": [{"elements": [{"text": "removed [IDENTIFIER_55259] from ZM today, account and data. came in on the support chat, they wrote to privacy@ as well", "type": "text"}], "type": "rich_text_section"}], "type": "rich_text"}]}, "team": "T04RZ2JAMM0", "ts": "1758636728.540759"}], "mrkdwn_in": ["text"], "private_channel_prompt": true, "text": "removed [IDENTIFIER_55259] from ZM today, account and data. came in on the support chat, they wrote to privacy@ as well", "ts": "1758636728.540759"}]',
   '2025-09-23 15:30:44+00', NULL, NULL, NULL, NULL, NULL, '{}');
COMMIT;

-- Linear label
BEGIN;
SELECT 1 / CASE WHEN (
  EXISTS (SELECT 1 FROM linear.linear_issue_labels WHERE lower(name) = 'privacy')
  OR (SELECT count(*) FROM linear.linear_projects WHERE id = '1061a4f4-bc6a-45ca-a5b6-7f73d5e0abe2' AND name = 'GoD - Beta') <> 1
  OR (SELECT count(*) FROM linear.linear_projects WHERE name = 'Zombie Match 3D') <> 1
) THEN 0 ELSE 1 END;
INSERT INTO linear.linear_issue_labels (id, name, color, description, team_id, created_at, updated_at, retired_at)
VALUES ('lbl_f0fc9547e272ef4d', 'Privacy', NULL, NULL, NULL, '2025-06-17T16:39:48Z', '2025-06-17T16:39:48Z', NULL);
COMMIT;

-- Drive / Sheets: Douglas's New SDK review sheet
BEGIN;
SELECT 1 / CASE WHEN (
  EXISTS (SELECT 1 FROM gdrive.drive_files WHERE id = 'f_26e5ea49305397d1ec0678' OR name = 'New SDK review.xlsx')
  OR EXISTS (SELECT 1 FROM gsheets.sheets_spreadsheets WHERE spreadsheet_id = 'f_26e5ea49305397d1ec0678' OR title = 'New SDK review')
  OR NOT EXISTS (SELECT 1 FROM gdrive.drive_files WHERE id = 'd_cd7849ec043ab3da107f8c' AND owner_email = 'douglas@harmonygames.co'
    AND mime_type = 'application/vnd.google-apps.folder')
) THEN 0 ELSE 1 END;
INSERT INTO gdrive.drive_files (
  id, name, mime_type, parents_json, owner_email, shared_with_emails_json,
  shared_roles_json, visibility_role, shared_groups_json, visibility, owners_json, modified_time,
  created_time, size, trashed, starred, content_path, web_view_link, icon_link, description,
  drive_id, content_text)
VALUES
  ('f_26e5ea49305397d1ec0678', 'New SDK review.xlsx', 'application/vnd.google-apps.spreadsheet', '["d_cd7849ec043ab3da107f8c"]',
   'douglas@harmonygames.co', '["simon.walker@harmonygames.co", "leonard.hayes@harmonygames.co", "arthur.blake@harmonygames.co"]',
   NULL, NULL, NULL, 'private', '["douglas@harmonygames.co"]', '2025-09-16 15:41:07+00',
   '2025-09-16 15:20:33+00', 9357, false, false, 'douglas@harmonygames.co/New SDK review.xlsx',
   'https://drive.google.com/file/d/15M0Z4HvP0ivE4nbqjbgEVvG08htiGjOH2aRHPqGAOd4/view', NULL, NULL,
   '15M0Z4HvP0ivE4nbqjbgEVvG08htiGjOH2aRHPqGAOd4', U&'Game,SDK,What it gets from us,Player data,Checked\000D\000ADomino Delights,Mixpanel,"funnel events with a random install id; no player ID, no device ID, IP not stored",No,2025-09-16\000D\000AZombie Match 3D,Crowdin,"the game text, and the ZM support replies go through it for translation with the player''s email and message",Yes,2025-09-16\000D\000A');
INSERT INTO gsheets.sheets_spreadsheets (spreadsheet_id, title, owner_email, shared_with_emails_json, visibility,
  drive_file_id, created_time, modified_time)
VALUES
  ('f_26e5ea49305397d1ec0678', 'New SDK review', 'douglas@harmonygames.co', '["simon.walker@harmonygames.co", "leonard.hayes@harmonygames.co", "arthur.blake@harmonygames.co"]', 'private', 'f_26e5ea49305397d1ec0678', '2025-09-16 15:20:33+00', '2025-09-16 15:41:07+00');
INSERT INTO gsheets.sheets_sheets (spreadsheet_id, sheet_id, title, index, row_count, column_count, grid_json)
VALUES
  ('f_26e5ea49305397d1ec0678', 0, 'All games', 0, 1000, 26,
   '[["Game", "SDK", "What it gets from us", "Player data", "Checked"], ["Domino Delights", "Mixpanel", "funnel events with a random install id; no player ID, no device ID, IP not stored", "No", "2025-09-16"], ["Zombie Match 3D", "Crowdin", "the game text, and the ZM support replies go through it for translation with the player''s email and message", "Yes", "2025-09-16"]]'),
  ('f_26e5ea49305397d1ec0678', 1, 'Zombie Match 3D', 1, 1000, 26,
   '[["SDK", "What it gets from us", "Player data", "Checked"], ["Crowdin", "the game text, and the ZM support replies go through it for translation with the player''s email and message", "Yes", "2025-09-16"]]');
COMMIT;


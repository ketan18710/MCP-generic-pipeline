WITH a(sid, member_only) AS (
  VALUES ('{{PERSONA_SLACK_ID}}', {{MEMBER_ONLY}})
),
coh AS (
  SELECT c.id, c.name, c.is_archived
  FROM slack.slack_channels c
  WHERE c.is_channel AND NOT c.is_im AND NOT c.is_mpim
    AND c.name NOT LIKE 'FC:%'
    AND (c.members_json ILIKE '%' || (SELECT sid FROM a) || '%'
         OR (NOT c.is_private
             AND NOT (SELECT member_only FROM a)))
),
m AS (
  SELECT h.channel_id, h.created_at,
         (h.subtype IS NULL
          AND h.bot_id IS NULL
          AND coalesce(h.is_activity_message, false) = false
          AND coalesce(btrim(h.text), '') <> ''
          AND coalesce(u.is_bot, false) = false) AS is_human
  FROM slack.slack_messages h
  LEFT JOIN slack.slack_users u ON u.id = h.user_id
  WHERE h.channel_id IN (SELECT id FROM coh)
    AND h.created_at < '{{UNIVERSE_DATE}}'
),
agg AS (
  SELECT c.id, c.name, c.is_archived,
         max(m.created_at) AS last_any,
         max(m.created_at) FILTER (WHERE m.is_human) AS last_human,
         count(m.channel_id) FILTER (WHERE m.is_human) AS humans
  FROM coh c
  LEFT JOIN m ON m.channel_id = c.id
  GROUP BY c.id, c.name, c.is_archived
),
calc AS (
  SELECT *,
         CASE WHEN last_human IS NULL THEN NULL
              ELSE (last_any::date - last_human::date) END AS gapd,
         CASE WHEN last_human IS NULL THEN 'no-human'
              WHEN last_any = last_human THEN 'person'
              ELSE 'system' END AS last_actor
  FROM agg
)
SELECT 'a_control' AS sec,
       'cohort + known rows' AS k,
       'rule=' || CASE WHEN (SELECT member_only FROM a)
                       THEN 'member_only'
                       ELSE 'public_or_member' END ||
       ' rows=' || count(*)::text ||
       ' gap_ctrl=' || coalesce(max(gapd) FILTER (
           WHERE name ILIKE '{{CTRL_GAP_CHANNEL_PAT}}')::text, '-') ||
       ' lasthum_ctrl=' || coalesce(max(
           to_char(last_human, 'YYYY-MM-DD')) FILTER (
           WHERE name = '{{CTRL_LASTHUMAN_CHANNEL}}'), '-') ||
       ' expect_{{EXPECT_CONTROL}}' AS v
FROM calc
UNION ALL
SELECT 'b_totals' AS sec,
       'the two headline numbers' AS k,
       'covered=' || count(*)::text ||
       ' misleading=' || count(*) FILTER (
           WHERE last_human IS NULL OR gapd > 0)::text AS v
FROM calc
UNION ALL
SELECT 'c_stats' AS sec,
       'supporting figures' AS k,
       'no_human=' || count(*) FILTER (WHERE last_human IS NULL)::text ||
       ' last_person=' || count(*) FILTER (
           WHERE last_actor = 'person')::text ||
       ' last_system=' || count(*) FILTER (
           WHERE last_actor = 'system')::text ||
       ' max_gap=' || coalesce(max(gapd)::text, '-') ||
       ' median_gap=' || coalesce(
           percentile_cont(0.5) WITHIN GROUP (ORDER BY gapd)::text, '-') ||
       ' ge60=' || count(*) FILTER (WHERE gapd >= 60)::text ||
       ' ge180=' || count(*) FILTER (WHERE gapd >= 180)::text AS v
FROM calc
UNION ALL
SELECT 'd_row' AS sec,
       name AS k,
       'arch=' || left(is_archived::text, 1) ||
       ' stop=' || coalesce(to_char(last_human, 'YYYY-MM-DD'), 'NONE') ||
       ' lastentry=' || coalesce(to_char(last_any, 'YYYY-MM-DD'), '-') ||
       ' actor=' || last_actor ||
       ' gap=' || coalesce(gapd::text, '-') ||
       ' humans=' || humans::text AS v
FROM calc
ORDER BY 1, 2;

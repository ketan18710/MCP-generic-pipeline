WITH z AS (
  SELECT s.ts, s.created_at AS ca, substr(s.user_id, 10, 4) AS u,
    coalesce(s.thread_ts_legacy, s.ts) AS root, s.text, s.files_json,
    (s.thread_ts_legacy IS NOT NULL AND s.thread_ts_legacy <> s.ts) AS rep
  FROM slack.slack_messages s
  WHERE s.channel_id = 'C08R8CHB0QL'
    AND s.created_at >= timestamptz '2025-06-01'
    AND s.created_at < timestamptz '2025-10-01 07:00+00'
),
cand AS (
  SELECT DISTINCT root FROM z
  WHERE rep AND ((u = '0012' AND ca >= timestamptz '2025-08-14')
    OR (u = '0026' AND ca >= timestamptz '2025-08-21')
    OR (u = '0038' AND ca >= timestamptz '2025-07-11'
      AND ca < timestamptz '2025-07-29'))
  UNION
  SELECT ts FROM z
  WHERE NOT rep AND u = '0005' AND ca >= timestamptz '2025-07-04'
    AND ca < timestamptz '2025-07-23'
)
SELECT 'a_control' AS sec, 'candidate_roots' AS k, count(*)::text AS v
FROM cand
UNION ALL
(SELECT 'k_thr', z.root || ' ' || z.ts,
  to_char(z.ca, 'MM-DD HH24:MI:SS') || ' ' || coalesce(z.u, 'bot')
  || ' | ' || left(regexp_replace(coalesce(z.text, ''), '\s+', ' ', 'g'), 90)
  || coalesce(' [file ' || substring(z.files_json FROM
  '"(?:name|title)": ?"([^"]{1,50})"') || ']', '')
FROM z JOIN cand ON cand.root = z.root
ORDER BY 2 LIMIT 500)
ORDER BY 1, 2;

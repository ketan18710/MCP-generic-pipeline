WITH w(u, r) AS (
  VALUES ('0016', 'second chance'), ('0016', 'continue screen'),
    ('0016', 'level clear'), ('0016', 'three stars?'), ('0016', '\mgold\M'),
    ('0016', 'what about'), ('0016', 'fly to'), ('0016', '\mslots?\M'),
    ('0016', 'can we add'), ('0016', 'per day'), ('0016', 'you play'),
    ('0016', 'slot effect'), ('0016', '\meffect'), ('0016', 'lets go with'),
    ('0016', 'tell martin'), ('0016', 'co-?op'), ('0016', 'sticker'),
    ('0016', '\mmenu'), ('0016', 'don''t'), ('0016', '\mkeep\M'),
    ('0016', 'open too'), ('0016', 'still need'), ('0016', 'long green'),
    ('0016', 'linear\.app'), ('0016', 'after all'), ('0016', 'skate board'),
    ('0016', '\mleave\M'), ('0016', 'is enough'), ('0016', 'paddle'),
    ('0016', 'reads small'), ('0016', 'survival'), ('0016', 'one more pass'),
    ('0016', 'next to the other'), ('0016', 'different enough'),
    ('0016', '\mthough\M'), ('0033', '\mhook'), ('0033', 'streak'),
    ('0033', 'can make'), ('0033', 'few options'), ('0033', 'reads well'),
    ('0033', 'small screens'), ('0033', 'still testing'),
    ('0033', '\mleonard'), ('0033', 'screen edge'), ('0033', 'is done too'),
    ('0033', '\mflash'), ('0038', 'glowing'), ('0038', 'green edge'),
    ('0038', 'screen edge'), ('0038', 'should flash'), ('0038', '\mslots'),
    ('0038', 'horde mode'), ('0038', '\mtower'), ('0002', 'vfx stuff'),
    ('0002', 'until the new'), ('0002', 'check with'), ('0002', 'sorted'),
    ('0002', '\mleonard'), ('0002', 'wants the'), ('0002', 'too much'),
    ('0002', 'could you do'), ('0002', 'per leonard'),
    ('0002', 'going with'), ('0002', '\minstead'), ('0002', 'is off'),
    ('0002', 'we''re doing'), ('0016', 'isn''t done'), ('0016', 'too small'),
    ('0016', 'after the fix'), ('0016', 'close it'), ('0016', 'add them'),
    ('0016', '\mlater\M')
),
m AS (
  SELECT substr(user_id, 10, 4) AS u, 'sl' AS s,
    lower(coalesce(text, '')) AS tx
  FROM slack.slack_messages
  WHERE user_id ~ '^EMPLOYEE_00(16|33|38|02)_SLACK_ID$'
    AND created_at >= timestamptz '2024-10-01 07:00+00'
    AND created_at < timestamptz '2025-10-01 07:00+00'
  UNION ALL
  SELECT substr(author_login, 10, 4), 'gh', lower(coalesce(body, ''))
  FROM github.github_pr_comments
  WHERE author_login ~ '^EMPLOYEE_00(16|33|38|02)_GITHUB'
    AND created_at >= timestamptz '2024-10-01 07:00+00'
    AND created_at < timestamptz '2025-10-01 07:00+00'
)
SELECT 'a_control' AS sec, 'msgs_365d ' || u || ' ' || s AS k,
  count(*)::text AS v
FROM m GROUP BY u, s
UNION ALL
SELECT 'b_word', w.u || ' ' || w.r,
  (SELECT count(*) FROM m WHERE m.u = w.u AND m.tx ~ w.r)::text
FROM w
ORDER BY 1, 2;

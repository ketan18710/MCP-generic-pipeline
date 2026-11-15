WITH w(u, r) AS (
  VALUES ('0016', 'second chance'), ('0016', 'continue screen'),
    ('0016', 'level clear'), ('0016', 'three stars?'), ('0016', '\mgold\M'),
    ('0016', 'what about'), ('0016', 'fly to'), ('0016', '\mslots?\M'),
    ('0016', 'can we add'), ('0016', 'per day'), ('0016', 'you play'),
    ('0016', 'for sharing'), ('0016', 'would be fun'), ('0016', 'holding up'),
    ('0016', 'slot effect'), ('0016', '\meffect'), ('0016', 'swap in'),
    ('0016', '\mswap'), ('0016', 'sticker'), ('0016', '\mmenu'),
    ('0016', 'for chat'), ('0016', 'don''t need'), ('0016', '\mkeep\M'),
    ('0016', 'open too'), ('0016', 'still need'), ('0016', 'long green'),
    ('0016', 'linear\.app'), ('0016', 'after all'), ('0016', 'skate board'),
    ('0016', '\mleave\M'), ('0016', 'add them'), ('0016', '\mlater\M'),
    ('0016', '\mskip\M'), ('0016', '\mdolls?\M'), ('0016', 'not making'),
    ('0016', 'now that'), ('0016', 'new hud'), ('0016', 'flying'),
    ('0016', '\msketch'), ('0016', '\midea\M'),
    ('0016', 'the score'), ('0016', 'busy enough'), ('0016', 'share screen'),
    ('0033', '\mhook'), ('0033', 'streak'), ('0033', 'can make'),
    ('0033', 'few options'), ('0033', 'will try'), ('0033', 'reads well'),
    ('0033', 'small screens'), ('0033', 'still testing'),
    ('0033', '\mleonard'), ('0033', 'screen edge'), ('0033', '\mflash'),
    ('0033', '\msent\M'), ('0033', 'sent it'), ('0033', '\mnow\M'),
    ('0038', 'glowing'), ('0038', 'green edge'), ('0038', 'screen edge'),
    ('0038', 'should flash'), ('0038', '\mslots'), ('0038', 'horde mode'),
    ('0038', '\mtower'), ('0038', '\mspawns?\M'), ('0038', 'small one'),
    ('0038', 'acid level'), ('0038', 'lets go with'), ('0038', 'green ring'),
    ('0038', '\mring\M'), ('0038', 'as they are'), ('0038', 'extra'),
    ('0038', '\mfine\M'), ('0038', '\meffect'), ('0038', '\mdrop\M'),
    ('0038', '\mcrack'), ('0038', 'look fine'), ('0038', 'under the'),
    ('0002', 'vfx stuff'), ('0002', 'until the new'), ('0002', 'check with'),
    ('0002', 'sorted'), ('0002', '\mleonard'), ('0002', 'wants the'),
    ('0002', 'too much'), ('0002', 'could you do'), ('0002', 'my list'),
    ('0002', 'add it'), ('0002', 'not doing'), ('0002', 'goes there'),
    ('0002', 'acid shader'), ('0002', 'is sorted'), ('0002', 'acid level'),
    ('0002', 'green ring'), ('0002', 'but not')
),
m AS (
  SELECT substr(user_id, 10, 4) AS u, lower(coalesce(text, '')) AS tx
  FROM slack.slack_messages
  WHERE user_id ~ '^EMPLOYEE_00(16|33|38|02)_SLACK_ID$'
    AND created_at >= timestamptz '2024-10-01 07:00+00'
    AND created_at < timestamptz '2025-10-01 07:00+00'
)
SELECT 'a_control' AS sec, 'msgs_365d ' || u AS k, count(*)::text AS v
FROM m GROUP BY u
UNION ALL
SELECT 'b_word', w.u || ' ' || w.r,
  (SELECT count(*) FROM m WHERE m.u = w.u AND m.tx ~ w.r)::text
FROM w
ORDER BY 1, 2;

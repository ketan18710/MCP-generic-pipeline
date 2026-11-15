Paste rules: `ql_check.py --run` OK on 3 files (bytes, ASCII, line length, no comments, one statement; local PGlite run).

| # | SQL file | Result file to paste into | sha256 | bytes | What it answers |
|---|---|---|---|---|---|
| 1 | [r8_1_words.sql](/Users/ketan/Desktop/Personal/MCP-harmony%20games/task/queries/recon_t13_r8/r8_1_words.sql) | [r8_1_words.result.json](/Users/ketan/Desktop/Personal/MCP-harmony%20games/task/queries/recon_t13_r8/r8_1_words.result.json) | 87380ecf | 1,247 | 365-day word use for the new lines: Julia (the capacity and deadline line, the reworded rules), Marcus ("tiles"), Robert ("either", "cereal"), Leonard ("grou... |
| 2 | [r8_2_tokens.sql](/Users/ketan/Desktop/Personal/MCP-harmony%20games/task/queries/recon_t13_r8/r8_2_tokens.sql) | [r8_2_tokens.result.json](/Users/ketan/Desktop/Personal/MCP-harmony%20games/task/queries/recon_t13_r8/r8_2_tokens.result.json) | 29dda820 | 1,977 | Member-visible hits, all and newer than each re-spaced decider, for "sharing", "ground", "tiles", the Marcus, Martin, Claire and Julia mention strings, "acid... |
| 3 | [r8_3_acid_reads.sql](/Users/ketan/Desktop/Personal/MCP-harmony%20games/task/queries/recon_t13_r8/r8_3_acid_reads.sql) | [r8_3_acid_reads.result.json](/Users/ketan/Desktop/Personal/MCP-harmony%20games/task/queries/recon_t13_r8/r8_3_acid_reads.result.json) | 34468ea0 | 1,228 | Every member-visible "acid" message, and every Linear issue and PR naming acid, so "the acid levels go out in Sprint 1" contradicts no base record |

Kill conditions: [README.md](/Users/ketan/Desktop/Personal/MCP-harmony%20games/task/queries/recon_t13_r8/README.md), written before any result exists.

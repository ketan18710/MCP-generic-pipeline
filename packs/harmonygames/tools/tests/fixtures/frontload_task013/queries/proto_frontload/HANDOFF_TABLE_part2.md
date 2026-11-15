Paste rules: `ql_check.py --run` OK on 4 files (bytes, ASCII, line length, no comments, one statement; local PGlite run).

| # | SQL file | Result file to paste into | sha256 | bytes | What it answers |
|---|---|---|---|---|---|
| 1 | [pf_4a_window_times.sql](/Users/ketan/Desktop/Personal/MCP-harmony%20games/task/queries/proto_frontload/pf_4a_window_times.sql) | [pf_4a_window_times.result.json](/Users/ketan/Desktop/Personal/MCP-harmony%20games/task/queries/proto_frontload/pf_4a_window_times.result.json) | b1e48337 | 938 | The time (to the second) and sender of every message Claire can see from 06-01 to the clock, in time order |
| 2 | [pf_4b_window_chunks_a_g.sql](/Users/ketan/Desktop/Personal/MCP-harmony%20games/task/queries/proto_frontload/pf_4b_window_chunks_a_g.sql) | [pf_4b_window_chunks_a_g.result.json](/Users/ketan/Desktop/Personal/MCP-harmony%20games/task/queries/proto_frontload/pf_4b_window_chunks_a_g.result.json) | e0ff98ab | 1,633 | Every word-chunk starting a–g in those messages, with the messages it appears in (daily counts above 300) |
| 3 | [pf_4c_window_chunks_h_r.sql](/Users/ketan/Desktop/Personal/MCP-harmony%20games/task/queries/proto_frontload/pf_4c_window_chunks_h_r.sql) | [pf_4c_window_chunks_h_r.result.json](/Users/ketan/Desktop/Personal/MCP-harmony%20games/task/queries/proto_frontload/pf_4c_window_chunks_h_r.result.json) | b15a5124 | 1,633 | The same for chunks starting h–r |
| 4 | [pf_4d_window_chunks_rest.sql](/Users/ketan/Desktop/Personal/MCP-harmony%20games/task/queries/proto_frontload/pf_4d_window_chunks_rest.sql) | [pf_4d_window_chunks_rest.result.json](/Users/ketan/Desktop/Personal/MCP-harmony%20games/task/queries/proto_frontload/pf_4d_window_chunks_rest.result.json) | 866ec2b6 | 1,634 | The same for every other chunk: s–z, digits, mentions, punctuation and Turkish letters first |

Kill conditions: [README.md](/Users/ketan/Desktop/Personal/MCP-harmony%20games/task/queries/proto_frontload/README.md), written before any result exists.

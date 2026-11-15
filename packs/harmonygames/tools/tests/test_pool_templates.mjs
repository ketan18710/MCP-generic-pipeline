// Fixture test for docs/query_library/pools/ (pipeline update P-2).
//   node tools/tests/test_pool_templates.mjs
// Builds a tiny base in PGlite, fills each template from P_examples.json, runs it, and checks results that were
// written before the run. The link texts are copied from task 013's saved results: the Drive link from
// recon_h3/h3_2a_item_hits.result.json and the Linear link from recon_n7/n7_2_zombies_n1.result.json.
const { PGlite } = await import(new URL("../seed_replay/node_modules/@electric-sql/pglite/dist/index.js", import.meta.url));
import fs from "fs";

const root = new URL("../../docs/query_library/pools/", import.meta.url);
const examples = JSON.parse(fs.readFileSync(new URL("P_examples.json", root), "utf8"));
const fill = (name) => {
  let sql = fs.readFileSync(new URL(name, root), "utf8");
  for (const [k, v] of Object.entries(examples[name])) sql = sql.replaceAll(`{{${k}}}`, v);
  if (sql.includes("{{")) throw new Error(`${name}: unfilled placeholder`);
  return sql;
};

const DRIVE = "here <https://drive.google.com/file/d/1oRLiOKpToF1iX6WxNY2ePGwaGfe1h38L/view?usp=sharing>";
const LINEAR = "see <https://linear.app/harmonygames-games/issue/ZOM-463/endless-horde-rewards-screen-vfx-implementation>";
const ART = "C08R8CHB0QL", DM = "D0000000001", OUT = "C0000000099";
const rows = [
  // ts, channel, user, text, thread parent ts, created_at
  ["1749000000.000100", ART, "EMPLOYEE_0002_SLACK_ID", "i'll fix it, don’t worry", null, "2025-06-04 01:20:00+00"],
  ["1749000100.000200", ART, "EMPLOYEE_0016_SLACK_ID", DRIVE, null, "2025-06-04 01:21:40+00"],
  ["1749000200.000300", ART, "EMPLOYEE_0016_SLACK_ID", "reply in window", "1749000100.000200", "2025-06-04 01:23:20+00"],
  ["1749000300.000400", DM, "EMPLOYEE_0005_SLACK_ID", LINEAR, null, "2025-06-04 01:25:00+00"],
  ["1749000400.000500", ART, "EMPLOYEE_0002_SLACK_ID", "reply to an old root", "1740000000.000001", "2025-06-04 01:26:40+00"],
  ["1749000500.000600", OUT, "EMPLOYEE_0002_SLACK_ID", "not visible to the persona", null, "2025-06-04 01:28:20+00"],
];

const db = new PGlite();
await db.exec(`
  CREATE SCHEMA slack; CREATE SCHEMA linear; CREATE SCHEMA github;
  CREATE TABLE slack.slack_channels (id text, members_json text, is_im boolean, is_mpim boolean);
  CREATE TABLE slack.slack_messages (id text, ts text, channel_id text, user_id text, text text,
    thread_ts_legacy text, reply_count int, reply_users_count int, latest_reply text, files_json text,
    created_at timestamptz);
  CREATE TABLE linear.linear_issues (id text, team_id text, description text);
  CREATE TABLE linear.linear_comments (issue_id text, body text);
  CREATE TABLE github.github_pull_requests (repo_id text, created_at timestamptz, body text);
  CREATE TABLE github.github_commits (repo_id text, message text);
  INSERT INTO slack.slack_channels VALUES
    ('${ART}', '["EMPLOYEE_0009_SLACK_ID"]', false, false),
    ('${DM}', '["EMPLOYEE_0009_SLACK_ID","EMPLOYEE_0005_SLACK_ID"]', true, false),
    ('${OUT}', '["EMPLOYEE_0002_SLACK_ID"]', false, false);
  INSERT INTO linear.linear_issues VALUES ('i1', 'team_ZOM', 'abc');
  INSERT INTO linear.linear_comments VALUES ('i1', 'hello');
  INSERT INTO github.github_pull_requests VALUES ('r1', '2025-07-01', 'body');
  INSERT INTO github.github_commits VALUES ('r1', 'msg');
`);
for (const [ts, ch, u, text, tl, ca] of rows) {
  await db.query(
    `INSERT INTO slack.slack_messages VALUES ($1,$2,$3,$4,$5,$6,0,0,NULL,'[]',$7)`,
    [`${ch}-${ts}`, ts, ch, u, text, tl, ca]);
}

const run = async (name) => (await db.query(fill(name))).rows;
let failures = 0;
const expect = (label, ok, detail = "") => {
  console.log(`${ok ? "PASS" : "FAIL"}  ${label}${ok ? "" : "  " + detail}`);
  if (!ok) failures++;
};

// P1: apostrophes stay inside words (straight and curly); no stray "ll" or "t" tokens.
const voc = await run("P1_vocab.sql");
const tok0002 = voc.filter(r => r.sec === "b_voc" && r.k.startsWith("0002 "))
  .flatMap(r => String(r.v).split(" | ")[1].split(" ").map(x => x.split(":")[0]));
expect("P1 keeps i'll", tok0002.includes("i'll"), JSON.stringify(tok0002));
expect("P1 keeps don’t (curly)", tok0002.includes("don’t"), JSON.stringify(tok0002));
expect("P1 no split 'll' token", !tok0002.includes("ll"), JSON.stringify(tok0002));

// P4b: chunks over 80 characters are split at link punctuation, so words inside long links are found.
const chunks = [];
for (const pred of ["p.tok ~ '^[a-g]'", "p.tok ~ '^[h-r]'", "p.tok !~ '^[a-r]'"]) {
  examples["P4b_window_chunks.sql"].CHUNK_PREDICATE = pred;
  const rs = await run("P4b_window_chunks.sql");
  for (const r of rs) if (r.sec === "c_tok") for (const it of String(r.v).split(" | ")[1].split(" ")) chunks.push(it.split("\t")[0]);
}
expect("P4b finds 'sharing' inside the Drive link", chunks.includes("sharing"), JSON.stringify(chunks));
expect("P4b finds 'horde' inside the Linear link", chunks.includes("horde"), JSON.stringify(chunks));
expect("P4b keeps a short chunk whole ('i'll')", chunks.includes("i'll"), JSON.stringify(chunks));
expect("P4b leaves out the non-member channel", !chunks.includes("visible"), JSON.stringify(chunks));

// P4a: five member-visible messages; channel dictionary; reply in window is a back-reference (2 - 1 = 1);
// reply to an old root carries x<parent ts>; roots carry an empty parent.
const times = await run("P4a_window_times.sql");
const chan = Object.fromEntries(times.filter(r => r.sec === "b_chan").map(r => [Number(r.k), r.v]));
const entries = times.filter(r => r.sec === "b_time").flatMap(r => String(r.v).split(" | ")[1].split(","));
expect("P4a window_msgs = 5", times.find(r => r.sec === "a_control").v === "5", JSON.stringify(times));
expect("P4a two channels in the dictionary", Object.keys(chan).length === 2, JSON.stringify(chan));
const parsed = entries.map(e => e.split("/"));
expect("P4a every entry has four fields", parsed.every(p => p.length === 4), JSON.stringify(entries));
expect("P4a in-window reply points back 1", parsed[2][3] === "1", JSON.stringify(entries));
expect("P4a old-root reply carries x<ts>", parsed[4][3] === "x1740000000.000001", JSON.stringify(entries));
expect("P4a roots carry an empty parent", parsed[0][3] === "" && parsed[1][3] === "", JSON.stringify(entries));
expect("P4a first gap counts from WINDOW_EPOCH", Number(parsed[0][0]) === 1749000000 - 1748736000, JSON.stringify(entries));

// P3: the dump names its own channel (pool_check reads it), and holds the home channel's four rows in range.
const dump = await run("P3_container_dump.sql");
expect("P3 a_chan row names the channel", dump.some(r => r.sec === "a_chan" && r.k === ART), JSON.stringify(dump.slice(0, 3)));
expect("P3 four home-channel rows", dump.filter(r => r.sec === "d_msg").length === 4, JSON.stringify(dump.length));

// P0: unfiltered size rows exist for member channels and senders.
const size = await run("P0_size.sql");
expect("P0 member rows only for member channels", size.filter(r => r.sec === "a_member").every(r => !r.k.startsWith(OUT)), JSON.stringify(size));
expect("P0 sender rows include 0002", size.some(r => r.sec === "b_sender" && r.k === "0002"), JSON.stringify(size));

console.log(failures ? `${failures} FAILED` : "all pool template fixture checks passed");
process.exit(failures ? 1 : 0);

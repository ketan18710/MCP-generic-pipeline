const { PGlite } = await import(new URL("../../../tools/seed_replay/node_modules/@electric-sql/pglite/dist/index.js", import.meta.url));
import fs from "fs";
import path from "path";

const [base, seed, ...sqls] = process.argv.slice(2);
const db = new PGlite();
await db.exec(fs.readFileSync(base, "utf8"));
if (seed && seed !== "-") await db.exec(fs.readFileSync(seed, "utf8"));
const hasChan = (await db.query(`SELECT to_regclass('slack.slack_channels') AS t`)).rows[0].t;
if (!hasChan) {
  await db.exec(`CREATE TABLE slack.slack_channels AS
    SELECT DISTINCT channel_id AS id,
      '["EMPLOYEE_0009_SLACK_ID"]'::text AS members_json,
      channel_id LIKE 'D%' AS is_im, channel_id = 'C80A50119914' AS is_mpim
    FROM slack.slack_messages`);
  console.log("note: mock base has no slack.slack_channels; stand-in built from message channel ids");
}
for (const f of sqls) {
  const t0 = Date.now();
  let rows;
  try {
    rows = (await db.query(fs.readFileSync(f, "utf8"))).rows;
  } catch (e) {
    console.log(`== ${path.basename(f)}: ERROR ${e.message}`);
    continue;
  }
  if (process.env.OUT) {
    fs.mkdirSync(process.env.OUT, { recursive: true });
    fs.writeFileSync(path.join(process.env.OUT, path.basename(f, ".sql") + ".result.json"), JSON.stringify(rows, null, 1));
  }
  const secs = {};
  for (const r of rows) secs[r.sec] = (secs[r.sec] || 0) + 1;
  console.log(`== ${path.basename(f)}: ${rows.length} rows in ${Date.now() - t0} ms, ${JSON.stringify(rows).length} bytes; sections ${JSON.stringify(secs)}`);
  const shown = {};
  for (const r of rows) {
    shown[r.sec] = (shown[r.sec] || 0) + 1;
    const nonAscii = /[^\x00-\x7f]/.test(String(r.v));
    if (shown[r.sec] <= 2 || (nonAscii && shown[r.sec] <= 6)) console.log(`   ${r.sec} | ${r.k} | ${String(r.v).slice(0, 240)}`);
  }
}

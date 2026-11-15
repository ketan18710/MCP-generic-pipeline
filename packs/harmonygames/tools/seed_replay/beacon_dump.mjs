// beacon_dump: the visible counters of a mock base, with or without a seed, as JSON for tools/beacon_check.py (P-13).
//   node tools/seed_replay/beacon_dump.mjs --base B.sql [--base B2.js ...] [--seed S.sql ...] --out snap.json
// A base is plain SQL or a .js file holding `const schema` and `const base` template literals (as seed_replay.js).
// Missing tables dump as empty, so a Slack-only base works.
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const here = path.dirname(fileURLToPath(import.meta.url));
const { PGlite } = await import(path.join(here, "node_modules/@electric-sql/pglite/dist/index.js"));

const args = process.argv.slice(2);
const bases = [], seeds = [];
let out = null;
for (let i = 0; i < args.length; i++) {
  if (args[i] === "--base") bases.push(args[++i]);
  else if (args[i] === "--seed") seeds.push(args[++i]);
  else if (args[i] === "--out") out = args[++i];
  else { console.error(`unknown argument ${args[i]}`); process.exit(2); }
}
if (!bases.length || !out) { console.error("usage: --base B [--seed S ...] --out snap.json"); process.exit(2); }

function sqlOf(file) {
  const text = fs.readFileSync(file, "utf8");
  if (!file.endsWith(".js")) return text;
  const parts = [...text.matchAll(/const (schema|base) = `([\s\S]*?)`;/g)].map((m) => m[2]);
  if (!parts.length) throw new Error(`${file}: no \`const schema\` or \`const base\` template literal`);
  return parts.join("\n");
}

const db = new PGlite();
for (const b of bases) await db.exec(sqlOf(b));
for (const s of seeds) await db.exec(sqlOf(s));

async function rows(q) {
  try { return (await db.query(q)).rows; } catch { return []; }
}

const snap = { bases, seeds, slack: {}, gh: {}, gh_comments: {}, lin: {}, lin_comments: {} };
for (const r of await rows(`SELECT id, ts, channel_id ch, thread_parent_id parent, reply_count rc,
    reply_users_count ru, latest_reply lr FROM slack.slack_messages`)) snap.slack[r.id] = r;
for (const r of await rows(`SELECT id, repo_id repo, 'issue' kind FROM github.github_issues
    UNION ALL SELECT id, repo_id, 'pr' FROM github.github_pull_requests`)) snap.gh[r.id] = { ...r, comments: 0 };
for (const t of ["github_pr_comments", "github_review_comments"]) {
  for (const r of await rows(`SELECT id, pr_id FROM github.${t}`)) {
    snap.gh_comments[r.id] = r.pr_id;
    if (!snap.gh[r.pr_id]) snap.gh[r.pr_id] = { id: r.pr_id, repo: null, kind: "unknown", comments: 0 };
    snap.gh[r.pr_id].comments += 1;
  }
}
for (const r of await rows(`SELECT id, identifier, team_id team FROM linear.linear_issues`)) snap.lin[r.id] = { ...r, comments: 0 };
for (const r of await rows(`SELECT id, issue_id FROM linear.linear_comments`)) {
  snap.lin_comments[r.id] = r.issue_id;
  if (!snap.lin[r.issue_id]) snap.lin[r.issue_id] = { id: r.issue_id, identifier: null, team: null, comments: 0 };
  snap.lin[r.issue_id].comments += 1;
}
fs.writeFileSync(out, JSON.stringify(snap));
console.log(`beacon_dump: ${Object.keys(snap.slack).length} slack, ${Object.keys(snap.gh).length} github, ` +
  `${Object.keys(snap.lin).length} linear records -> ${out}`);

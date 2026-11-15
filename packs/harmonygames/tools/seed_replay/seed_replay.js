#!/usr/bin/env node
// seed_replay: replay a seed SQL file block by block on a local Postgres (PGlite), and report what each
// block changed. Usage, modes and the base snapshot: README.md beside this file. Retro: E6, E19, E20.
'use strict';
const fs = require('fs');
const path = require('path');

const USAGE = `usage:
  node tools/seed_replay/seed_replay.js fresh   --base B [--base B2 ...] SEED.sql [SEED2.sql ...]
  node tools/seed_replay/seed_replay.js repaste --base B ... SEED.sql [...]
  node tools/seed_replay/seed_replay.js delta   --base B ... --seed LIVE.sql [...] DELTA.sql [...] [--expect FRESH.sql ...]
  node tools/seed_replay/seed_replay.js compare --base B ... --left A.sql [...] --right C.sql [...]
  node tools/seed_replay/seed_replay.js lint    [--clock YYYY-MM-DD] SEED.sql [SEED2.sql ...]
  node tools/seed_replay/seed_replay.js --self-test
options: --ignore SCHEMA.TABLE (repeatable), --keys N (row keys shown per table; default 0 for fresh, 3 otherwise), --clock YYYY-MM-DD`;

// ------------------------------------------------------------------ hg_injection_lint checks (Oct 2026)
// Mirrors Evals/tools/hg_injection_lint.py and Evals/references/schema/injection.json (docs/v3/recon/eval_refs/2026-10-24_quotes/).

const JSON_OBJECT_COLS = new Set([
  'start_json', 'end_json', 'data_json', 'metadata_json', 'prefs_json', 'labelnames_json', 'badges_json',
]);
const JSON_ARRAY_COLS = new Set([
  'shared_with_emails_json', 'attendees_json', 'rrule_json', 'style_runs_json', 'parents_json', 'owners_json',
  'parent_shas_json', 'labels_json', 'assignee_logins_json', 'requested_reviewer_logins_json', 'topics_json',
  'label_ids_json', 'to_json', 'cc_json', 'bcc_json', 'reply_to_json', 'headers_json', 'attachments_meta_json',
  'links_json', 'relations_json', 'state_history_json', 'members_json', 'reactions_json', 'files_json',
  'attachments_json', 'memberids_json', 'idmembers_json', 'idlabels_json', 'boardids_json',
]);
const LINEAR_TEXT_TS_COLS = new Set([
  'created_at', 'updated_at', 'started_at', 'completed_at', 'canceled_at', 'archived_at',
]);
const LINEAR_TEXT_DATE_COLS = new Set(['due_date', 'start_date', 'target_date']);
const GENERATED_COLS = new Set(['text_fts', 'body_text_fts']);
const PADDING_COMMENT_RE = /\b(tool calls?|pass rates?|hardness|difficulty|decoys?|distractors?|rubrics?|graders?|the agent|trajector(?:y|ies))\b/i;
const GRADER_TEXT_RE = /\b(the agent should|final response|ground truth|answer key|pass rate|red herring|distractor)\b/i;

function splitSqlValues(tupleText) {
  const vals = [];
  let cur = '';
  let i = 0;
  const n = tupleText.length;
  let depth = 0;
  while (i < n) {
    const c = tupleText[i];
    if (c === "'") {
      cur += c;
      i++;
      while (i < n) {
        cur += tupleText[i];
        if (tupleText[i] === "'") {
          if (tupleText[i + 1] === "'") { cur += tupleText[i + 1]; i += 2; continue; }
          i++;
          break;
        }
        i++;
      }
      continue;
    }
    if (c === '(') depth++;
    else if (c === ')') depth = Math.max(0, depth - 1);
    else if (c === ',' && depth === 0) {
      vals.push(cur.trim());
      cur = '';
      i++;
      continue;
    }
    cur += c;
    i++;
  }
  if (cur.trim()) vals.push(cur.trim());
  return vals;
}

function unquoteSqlLiteral(expr) {
  const s = expr.trim();
  if (s.startsWith("'") && s.endsWith("'") && s.length >= 2) {
    return s.slice(1, -1).replace(/''/g, "'");
  }
  return null;
}

function lintSql(sql, file, clock = '2026-02-14') {
  const line = lineOf(sql);
  const name = path.basename(file);
  const fails = [];
  const checks = [];
  const clockIso = `${clock}T00:00:00Z`;

  // 1. Scan comments for padding_comment and strip comments/strings for wall-clock scan
  let i = 0;
  const n = sql.length;
  let codeOnly = '';
  while (i < n) {
    if (sql[i] === '-' && sql[i + 1] === '-') {
      const j = sql.indexOf('\n', i);
      const comment = sql.slice(i, j < 0 ? n : j);
      const m = PADDING_COMMENT_RE.exec(comment);
      if (m) checks.push(`${name}:${line(i)} CHECK padding_comment: SQL comment mentions ${JSON.stringify(m[1])}`);
      i = j < 0 ? n : j + 1;
      codeOnly += '\n';
      continue;
    }
    if (sql[i] === '/' && sql[i + 1] === '*') {
      const start = i;
      let depth = 1;
      i += 2;
      while (i < n && depth) {
        if (sql.startsWith('/*', i)) { depth++; i += 2; }
        else if (sql.startsWith('*/', i)) { depth--; i += 2; }
        else i++;
      }
      const comment = sql.slice(start, i);
      const m = PADDING_COMMENT_RE.exec(comment);
      if (m) checks.push(`${name}:${line(start)} CHECK padding_comment: SQL comment mentions ${JSON.stringify(m[1])}`);
      codeOnly += ' ';
      continue;
    }
    if (sql[i] === "'") {
      const start = i;
      const escapes = /[eE]/.test(sql[i - 1] || '') && !/\w/.test(sql[i - 2] || '');
      i++;
      while (i < n) {
        if (escapes && sql[i] === '\\') { i += 2; continue; }
        if (sql[i] === "'") { if (sql[i + 1] === "'") { i += 2; continue; } break; }
        i++;
      }
      i++;
      const lit = sql.slice(start + 1, i - 1).replace(/''/g, "'");
      if (lit.length >= 12) {
        const gm = GRADER_TEXT_RE.exec(lit);
        if (gm) checks.push(`${name}:${line(start)} CHECK grader_language: injected text matches ${JSON.stringify(gm[1])}`);
      }
      codeOnly += "''";
      continue;
    }
    codeOnly += sql[i];
    i++;
  }

  // 2. Wall-clock functions (future_date)
  for (const m of codeOnly.matchAll(/\b(now\s*\(\s*\)|current_timestamp\b|clock_timestamp\s*\(\s*\))/gi)) {
    fails.push(`${name}:${line(m.index)} FAIL future_date: wall-clock function ${m[1]} resolves after ${clock} clock; use a fixed timestamp`);
  }

  // 3. Per-statement checks on INSERT and UPDATE
  for (const s of statements(sql)) {
    const st = sql.slice(s.start, s.end);
    const lno = line(s.start);
    const ins = /^\s*INSERT\s+INTO\s+([A-Za-z0-9_."]+)\s*\(([^)]+)\)\s*VALUES\s*\(([\s\S]+)\)\s*;?\s*$/i.exec(st);
    if (ins) {
      const table = ins[1].replace(/"/g, '').toLowerCase();
      const cols = ins[2].split(',').map((c) => c.replace(/"/g, '').trim().toLowerCase());
      for (const c of cols) {
        if (GENERATED_COLS.has(c)) {
          fails.push(`${name}:${lno} FAIL generated_column: INSERT sets ${table}.${c}; leave generated fts columns out of INSERT`);
        }
      }
      if ((table === 'linear.linear_issues' || table === 'linear_issues') && !cols.includes('state_history_json')) {
        fails.push(`${name}:${lno} FAIL missing_required: INSERT into ${table} omits state_history_json (NOT NULL in live DB; use '[]')`);
      }
      // Check first tuple values if single tuple or simple values
      const firstTuple = ins[3].trim().replace(/^\(/, '').replace(/\)\s*$/, '');
      if (!/\)\s*,\s*\(/.test(ins[3])) {
        const vals = splitSqlValues(firstTuple);
        if (vals.length === cols.length) {
          for (let k = 0; k < cols.length; k++) {
            const col = cols[k];
            const rawVal = vals[k];
            const lit = unquoteSqlLiteral(rawVal);
            if (table.includes('linear_') && LINEAR_TEXT_TS_COLS.has(col)) {
              if (/::\s*timestamp|now\s*\(/i.test(rawVal) || (lit !== null && !/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/.test(lit))) {
                fails.push(`${name}:${lno} FAIL text_time_format: ${table}.${col} must be exact text 'YYYY-MM-DDTHH:MM:SSZ' (got ${rawVal})`);
              }
            }
            if (table.includes('linear_') && LINEAR_TEXT_DATE_COLS.has(col) && lit !== null) {
              if (!/^\d{4}-\d{2}-\d{2}$/.test(lit)) {
                fails.push(`${name}:${lno} FAIL text_time_format: ${table}.${col} must be exact text 'YYYY-MM-DD' (got ${rawVal})`);
              }
            }
            if (lit !== null && ( LINEAR_TEXT_TS_COLS.has(col) || col === 'created_at' || col === 'updated_at' )) {
              const iso = lit.replace(' ', 'T');
              if (/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}/.test(iso) && iso > clockIso) {
                fails.push(`${name}:${lno} FAIL future_date: ${table}.${col} value ${lit} is after clock ${clockIso}`);
              }
            }
            if (lit !== null && (JSON_OBJECT_COLS.has(col) || JSON_ARRAY_COLS.has(col))) {
              let parsed;
              try {
                parsed = JSON.parse(lit);
              } catch (e) {
                fails.push(`${name}:${lno} FAIL json_shape: ${table}.${col} is not valid JSON (${rawVal})`);
                continue;
              }
              const isArr = Array.isArray(parsed);
              const isObj = parsed !== null && typeof parsed === 'object' && !isArr;
              if (JSON_ARRAY_COLS.has(col) && !isArr) {
                fails.push(`${name}:${lno} FAIL json_shape: ${table}.${col} must be a JSON array '[]', got ${rawVal}`);
              } else if (JSON_OBJECT_COLS.has(col) && !isObj) {
                fails.push(`${name}:${lno} FAIL json_shape: ${table}.${col} must be a JSON object '{}', got ${rawVal}`);
              }
            }
          }
        }
      }
    }
    const upd = /^\s*UPDATE\s+([A-Za-z0-9_."]+)\s+SET\s+([\s\S]+?)(?:\bWHERE\b|$)/i.exec(st);
    if (upd) {
      const table = upd[1].replace(/"/g, '').toLowerCase();
      const setPart = upd[2];
      for (const gcol of GENERATED_COLS) {
        const re = new RegExp(`\\b${gcol}\\s*=\\s*(?!DEFAULT\\b)`, 'i');
        if (re.test(setPart)) {
          fails.push(`${name}:${lno} FAIL generated_column: UPDATE sets ${table}.${gcol} to non-DEFAULT`);
        }
      }
    }
  }
  return { fails, checks };
}

function loadPGlite() {
  try {
    return require('@electric-sql/pglite').PGlite;
  } catch (e) {
    console.error('seed_replay: @electric-sql/pglite not found. Run `npm install` in tools/seed_replay, or set '
      + 'NODE_PATH to a node_modules folder that has it (README.md, "Install").');
    process.exit(2);
  }
}

// ------------------------------------------------------------------ splitting

function statements(sql) {
  const out = [];
  const n = sql.length;
  let i = 0;
  let start = -1;
  while (i < n) {
    const c = sql[i];
    const d = sql[i + 1];
    if (c === '-' && d === '-') {
      const j = sql.indexOf('\n', i);
      i = j < 0 ? n : j + 1;
      continue;
    }
    if (c === '/' && d === '*') {
      let depth = 1;
      i += 2;
      while (i < n && depth) {
        if (sql.startsWith('/*', i)) { depth++; i += 2; } else if (sql.startsWith('*/', i)) { depth--; i += 2; } else i++;
      }
      continue;
    }
    if (start < 0 && !/\s/.test(c)) start = i;
    if (c === "'") {
      const escapes = /[eE]/.test(sql[i - 1] || '') && !/\w/.test(sql[i - 2] || '');
      i++;
      while (i < n) {
        if (escapes && sql[i] === '\\') { i += 2; continue; }
        if (sql[i] === "'") { if (sql[i + 1] === "'") { i += 2; continue; } break; }
        i++;
      }
      i++;
      continue;
    }
    if (c === '"') {
      i++;
      while (i < n && !(sql[i] === '"' && sql[i + 1] !== '"')) i += sql[i] === '"' ? 2 : 1;
      i++;
      continue;
    }
    if (c === '$' && !/[\w$]/.test(sql[i - 1] || '')) {
      const m = /^\$([A-Za-z_][A-Za-z0-9_]*)?\$/.exec(sql.slice(i, i + 64));
      if (m) {
        const j = sql.indexOf(m[0], i + m[0].length);
        i = j < 0 ? n : j + m[0].length;
        continue;
      }
    }
    if (c === ';') {
      if (start >= 0) out.push({ start, end: i + 1 });
      start = -1;
    }
    i++;
  }
  if (start >= 0) out.push({ start, end: n });
  return out;
}

function lineOf(sql) {
  const starts = [0];
  for (let i = 0; i < sql.length; i++) if (sql[i] === '\n') starts.push(i + 1);
  return (pos) => {
    let lo = 0;
    let hi = starts.length - 1;
    while (lo < hi) {
      const mid = (lo + hi + 1) >> 1;
      if (starts[mid] <= pos) lo = mid; else hi = mid - 1;
    }
    return lo + 1;
  };
}

// A paste unit: a BEGIN ... COMMIT block, or a run of statements outside any block ("loose").
function units(sql, file) {
  const line = lineOf(sql);
  const name = path.basename(file);
  const out = [];
  let cur = null;
  let blocks = 0;
  let loose = 0;
  for (const s of statements(sql)) {
    s.text = sql.slice(s.start, s.end);
    const word = (s.text.match(/^[A-Za-z]+/) || [''])[0].toUpperCase();
    const opens = word === 'BEGIN' || (word === 'START' && /^START\s+TRANSACTION/i.test(s.text));
    if (opens) {
      if (cur) out.push(cur);
      cur = { kind: 'block', n: ++blocks, stmts: [s] };
      continue;
    }
    if (cur && cur.kind === 'block') {
      cur.stmts.push(s);
      if (['COMMIT', 'END', 'ROLLBACK'].includes(word)) { cur.closed = word; out.push(cur); cur = null; }
      continue;
    }
    if (!cur) cur = { kind: 'loose', n: ++loose, stmts: [] };
    cur.stmts.push(s);
  }
  if (cur) out.push(cur);
  for (const u of out) {
    const first = u.stmts[0];
    const last = u.stmts[u.stmts.length - 1];
    u.sql = sql.slice(first.start, last.end);
    u.label = `${u.kind} ${u.n} (${name} ${line(first.start)}-${line(last.end - 1)})`;
    const inner = u.kind === 'block' ? u.stmts.slice(1, u.closed ? -1 : undefined) : u.stmts;
    u.inner = inner.length ? sql.slice(inner[0].start, inner[inner.length - 1].end) : '';
    if (u.kind === 'block' && !u.closed) u.label += ' UNCLOSED';
  }
  return out;
}

function unitsOf(files) {
  return files.flatMap((f) => units(fs.readFileSync(f, 'utf8'), f));
}

// The originals keep the mock base as two template literals, `schema` and `base`, in a .js file.
function baseSql(file) {
  const text = fs.readFileSync(file, 'utf8');
  if (!file.endsWith('.js')) return text;
  const parts = [...text.matchAll(/const (schema|base) = `([\s\S]*?)`;/g)].map((m) => m[2]);
  if (!parts.length) throw new Error(`${file}: no \`const schema\` or \`const base\` template literal`);
  return parts.join('\n');
}

// ------------------------------------------------------------------ database state

const ident = (x) => '"' + String(x).replace(/"/g, '""') + '"';
const literal = (x) => "'" + String(x).replace(/'/g, "''") + "'";

async function open(PGlite, bases) {
  const db = new PGlite();
  await db.exec("SET TIME ZONE 'UTC'");
  for (const b of bases) {
    try {
      await db.exec(baseSql(b));
    } catch (e) {
      throw new Error(`base ${b}: ${e.message}`);
    }
  }
  return db;
}

// Rows keyed by primary key (or a multiset of row hashes when a table has none); tsvector columns are
// derived and left out.
async function snapshot(db, ignore) {
  const cols = await db.query(`SELECT c.table_schema AS s, c.table_name AS t,
      coalesce(array_agg(c.column_name::text) FILTER (WHERE c.data_type = 'tsvector'), '{}') AS skip
    FROM information_schema.columns c
    JOIN information_schema.tables tb ON tb.table_schema = c.table_schema AND tb.table_name = c.table_name
    WHERE tb.table_type = 'BASE TABLE' AND c.table_schema NOT IN ('pg_catalog', 'information_schema')
    GROUP BY 1, 2 ORDER BY 1, 2`);
  const keys = await db.query(`SELECT k.table_schema AS s, k.table_name AS t,
      array_agg(k.column_name::text ORDER BY k.ordinal_position) AS cols
    FROM information_schema.table_constraints tc
    JOIN information_schema.key_column_usage k ON k.constraint_name = tc.constraint_name
      AND k.table_schema = tc.table_schema AND k.table_name = tc.table_name
    WHERE tc.constraint_type = 'PRIMARY KEY' GROUP BY 1, 2`);
  const pk = new Map(keys.rows.map((r) => [`${r.s}.${r.t}`, r.cols]));
  const out = new Map();
  for (const { s, t, skip } of cols.rows) {
    const name = `${s}.${t}`;
    if (ignore.includes(name)) continue;
    const key = pk.get(name);
    const keyExpr = key ? `jsonb_build_array(${key.map((c) => 'x.' + ident(c)).join(', ')})::text` : 'NULL';
    const minus = skip.map((c) => ` - ${literal(c)}`).join('');
    const r = await db.query(`SELECT ${keyExpr} AS k, md5((to_jsonb(x)${minus})::text) AS h FROM ${ident(s)}.${ident(t)} x`);
    const rows = new Map();
    for (const { k, h } of r.rows) {
      if (key) rows.set(k, h); else rows.set(h, (rows.get(h) || 0) + 1);
    }
    out.set(name, { keyed: Boolean(key), rows, count: r.rows.length, skip });
  }
  return out;
}

function diff(a, b) {
  const tables = [];
  for (const name of new Set([...a.keys(), ...b.keys()])) {
    const A = a.get(name) || { keyed: true, rows: new Map(), count: 0 };
    const B = b.get(name) || { keyed: A.keyed, rows: new Map(), count: 0 };
    const t = { name, before: A.count, after: B.count, added: [], removed: [], changed: [] };
    if (A.keyed && B.keyed) {
      for (const [k, h] of B.rows) if (!A.rows.has(k)) t.added.push(k); else if (A.rows.get(k) !== h) t.changed.push(k);
      for (const k of A.rows.keys()) if (!B.rows.has(k)) t.removed.push(k);
    } else {
      for (const [h, n] of B.rows) for (let i = (A.rows.get(h) || 0); i < n; i++) t.added.push('(no key)');
      for (const [h, n] of A.rows) for (let i = (B.rows.get(h) || 0); i < n; i++) t.removed.push('(no key)');
    }
    t.total = t.added.length + t.removed.length + t.changed.length;
    if (t.total) tables.push(t);
  }
  return { tables, total: tables.reduce((s, t) => s + t.total, 0) };
}

function describe(d, keys) {
  if (!d.total) return '0 rows changed';
  const parts = d.tables.map((t) => {
    const counts = [t.added.length && `+${t.added.length}`, t.removed.length && `-${t.removed.length}`,
      t.changed.length && `~${t.changed.length}`].filter(Boolean).join(' ');
    const sample = keys ? [...t.added, ...t.removed, ...t.changed].filter((k) => k !== '(no key)').slice(0, keys) : [];
    return `${t.name} ${counts}` + (sample.length ? ` [${sample.join(', ')}]` : '');
  });
  return `${d.total} row(s) changed: ${parts.join('; ')}`;
}

function failure(e) {
  const msg = String(e.message || e).split('\n')[0];
  return { status: /division by zero/i.test(msg) ? 'refused' : 'error', message: msg };
}

async function apply(db, u, ignore) {
  const before = await snapshot(db, ignore);
  let result = { status: 'ok' };
  try {
    await db.exec(u.sql);
  } catch (e) {
    result = failure(e);
    await db.exec('ROLLBACK').catch(() => {});
  }
  result.diff = diff(before, await snapshot(db, ignore));
  return result;
}

// One unit on the current state inside a transaction that is rolled back, so every unit sees the same state.
async function alone(db, u, ignore, before) {
  let result = { status: 'ok', diff: { tables: [], total: 0 } };
  try {
    await db.exec('BEGIN;\n' + u.inner);
    result.diff = diff(before, await snapshot(db, ignore));
  } catch (e) {
    result = Object.assign(failure(e), { diff: { tables: [], total: 0 } });
  }
  await db.exec('ROLLBACK').catch(() => {});
  return result;
}

function status(r) {
  if (r.status === 'refused') return 'refused by its guard (division by zero)';
  if (r.status === 'error') return `ABORTED: ${r.message}`;
  return 'OK';
}

// ------------------------------------------------------------------ modes

async function applyAll(db, list, ignore, print, keys) {
  const tally = { ok: 0, refused: 0, error: 0, results: [] };
  for (const u of list) {
    const r = await apply(db, u, ignore);
    tally[r.status]++;
    tally.results.push([u, r]);
    if (print) print(`  ${u.label.padEnd(44)} ${status(r)}${r.status === 'ok' || r.diff.total ? ', ' + describe(r.diff, keys) : ''}`);
  }
  return tally;
}

function summary(list, t) {
  const blocks = list.filter((u) => u.kind === 'block').length;
  return `  ${list.length} unit(s) (${blocks} blocks, ${list.length - blocks} loose): ${t.ok} applied, `
    + `${t.refused} refused by a guard, ${t.error} aborted`;
}

async function fresh(PGlite, o, out) {
  const db = await open(PGlite, o.base);
  const base = await snapshot(db, o.ignore);
  const list = unitsOf(o.files);
  out.push(`== fresh: base ${o.base.join(' + ')}; seed ${o.files.join(' + ')}`);
  const t = await applyAll(db, list, o.ignore, (l) => out.push(l), o.keys);
  out.push(summary(list, t));
  const d = diff(base, await snapshot(db, o.ignore));
  out.push('  tables changed from base (rows before -> after):');
  for (const x of d.tables) out.push(`    ${x.name.padEnd(40)} ${x.before} -> ${x.after} (+${x.added.length} -${x.removed.length} ~${x.changed.length})`);
  let lintFails = 0;
  for (const f of o.files) {
    const lr = lintSql(fs.readFileSync(f, 'utf8'), f, o.clock || '2026-02-14');
    lintFails += lr.fails.length;
    for (const msg of [...lr.fails, ...lr.checks]) out.push(`  lint: ${msg}`);
  }
  return t.refused + t.error + lintFails ? 1 : 0;
}

async function lintMode(_PGlite, o, out) {
  const clock = o.clock || '2026-02-14';
  out.push(`== lint (hg_injection_lint checks, clock ${clock}): ${o.files.join(' + ')}`);
  let fails = 0;
  let checks = 0;
  for (const f of o.files) {
    const lr = lintSql(fs.readFileSync(f, 'utf8'), f, clock);
    fails += lr.fails.length;
    checks += lr.checks.length;
    for (const msg of [...lr.fails, ...lr.checks]) out.push(`  ${msg}`);
  }
  out.push(`  result: ${fails} FAIL(s), ${checks} CHECK(s)`);
  return fails ? 1 : 0;
}

async function repaste(PGlite, o, out) {
  const db = await open(PGlite, o.base);
  const list = unitsOf(o.files);
  out.push(`== repaste: base ${o.base.join(' + ')}; seed ${o.files.join(' + ')}`);
  const t = await applyAll(db, list, o.ignore, null, o.keys);
  out.push(summary(list, t) + ' (building the final state)');
  if (t.error) out.push('  WARNING: the final state is not the intended one; read `fresh` first');
  const final = await snapshot(db, o.ignore);
  out.push('  each unit pasted again, alone, on the final state (rolled back after); expected: refused or 0 rows');
  const unsafe = [];
  let aborted = 0;
  for (const u of list) {
    const r = await alone(db, u, o.ignore, final);
    if (r.status === 'error') aborted++;
    if (r.diff.total) unsafe.push(`${u.kind} ${u.n}`);
    const mark = r.diff.total ? '  UNSAFE' : '';
    out.push(`  ${u.label.padEnd(44)} ${status(r)}${r.status === 'ok' ? ', ' + describe(r.diff, o.keys) : ''}${mark}`);
  }
  out.push(unsafe.length ? `  result: ${unsafe.length} of ${list.length} unit(s) change rows when pasted again: ${unsafe.join(', ')}`
    : `  result: every unit is safe to paste again`);
  if (aborted) out.push(`  note: ${aborted} unit(s) abort without a guard; on the Explorer that leaves the tab needing ROLLBACK;`);
  return unsafe.length || t.error ? 1 : 0;
}

async function delta(PGlite, o, out) {
  if (!o.seed.length || !o.files.length) throw new Error('delta needs --seed LIVE.sql and at least one DELTA.sql');
  const db = await open(PGlite, o.base);
  const live = unitsOf(o.seed);
  const list = unitsOf(o.files);
  out.push(`== delta: base ${o.base.join(' + ')}; live ${o.seed.join(' + ')}; delta ${o.files.join(' + ')}`);
  const t0 = await applyAll(db, live, o.ignore, null, o.keys);
  out.push(summary(live, t0) + ' (the live state)');
  out.push('  delta, first paste:');
  const t1 = await applyAll(db, list, o.ignore, (l) => out.push(l), o.keys);
  const once = await snapshot(db, o.ignore);
  out.push('  delta, second paste (expected: refused or 0 rows):');
  await applyAll(db, list, o.ignore, (l) => out.push(l), o.keys);
  const twice = diff(once, await snapshot(db, o.ignore));
  out.push(`  delta twice vs delta once: ${describe(twice, o.keys)}`);
  let bad = t0.error + t0.refused + t1.error + t1.refused + (twice.total ? 1 : 0);
  if (o.expect.length) {
    const ref = await open(PGlite, o.base);
    const tr = await applyAll(ref, unitsOf(o.expect), o.ignore, null, o.keys);
    const d = diff(await snapshot(ref, o.ignore), once);
    out.push(`  live + delta vs fresh ${o.expect.join(' + ')} (${tr.ok} units applied): ${describe(d, o.keys)}`);
    bad += d.total ? 1 : 0;
  }
  return bad ? 1 : 0;
}

async function compare(PGlite, o, out) {
  if (!o.left.length || !o.right.length) throw new Error('compare needs --left and --right files');
  const states = [];
  for (const side of [o.left, o.right]) {
    const db = await open(PGlite, o.base);
    const t = await applyAll(db, unitsOf(side), o.ignore, null, o.keys);
    states.push([await snapshot(db, o.ignore), t]);
  }
  out.push(`== compare: base ${o.base.join(' + ')}`);
  out.push(`  left  ${o.left.join(' + ')}: ${states[0][1].ok} applied, ${states[0][1].refused} refused, ${states[0][1].error} aborted`);
  out.push(`  right ${o.right.join(' + ')}: ${states[1][1].ok} applied, ${states[1][1].refused} refused, ${states[1][1].error} aborted`);
  const d = diff(states[0][0], states[1][0]);
  out.push(`  ${'table'.padEnd(40)} ${'left'.padStart(6)} ${'right'.padStart(6)}  added removed changed (right vs left)`);
  for (const x of d.tables) {
    const sample = [...x.added, ...x.removed, ...x.changed].filter((k) => k !== '(no key)').slice(0, o.keys);
    out.push(`  ${x.name.padEnd(40)} ${String(x.before).padStart(6)} ${String(x.after).padStart(6)}  `
      + `${String(x.added.length).padStart(5)} ${String(x.removed.length).padStart(7)} ${String(x.changed.length).padStart(7)}`
      + (sample.length ? `  [${sample.join(', ')}]` : ''));
  }
  out.push(d.total ? `  result: ${d.tables.length} table(s), ${d.total} row(s) differ` : '  result: identical');
  return d.total ? 1 : 0;
}

// ------------------------------------------------------------------ self-test

const TEST_BASE = `
CREATE SCHEMA app;
CREATE TABLE app.notes (id text PRIMARY KEY, body text,
  fts tsvector GENERATED ALWAYS AS (to_tsvector('english', coalesce(body, ''))) STORED);
CREATE TABLE app.log (msg text);
INSERT INTO app.notes (id, body) VALUES ('base1', 'hello; world');
`;
const BLOCK_1 = `BEGIN;
SELECT 1 / CASE WHEN EXISTS (SELECT 1 FROM app.notes WHERE id = 'n1') THEN 0 ELSE 1 END;
INSERT INTO app.notes (id, body) VALUES ('n1', 'first'); -- the guard tests this block's own row; safe
COMMIT;`;
const BLOCK_2 = `BEGIN;
SELECT 1 / CASE WHEN EXISTS (SELECT 1 FROM app.notes WHERE id = 'tmp') THEN 0 ELSE 1 END;
INSERT INTO app.notes (id, body) VALUES ('tmp', $x$it's; temporary$x$);
COMMIT;`;
const BLOCK_3 = `BEGIN;
/* removes block 2's guard row, so block 2 is unsafe to paste again; like L1_003 block 16 */
DELETE FROM app.notes WHERE id = 'tmp';
UPDATE app.notes SET body = 'first, edited' WHERE id = 'n1' AND body = 'first';
COMMIT;`;
const TEST_SEED = `-- a loose statement first; its semicolons sit in quotes
INSERT INTO app.log VALUES ('loose; one'), (E'two\\'; quoted');

${BLOCK_1}

${BLOCK_2}

${BLOCK_3}
`;

async function selfTest(PGlite) {
  const failures = [];
  const check = (label, got, want) => {
    if (JSON.stringify(got) !== JSON.stringify(want)) failures.push(`${label}: got ${JSON.stringify(got)}, want ${JSON.stringify(want)}`);
  };
  const list = units(TEST_SEED, 'seed.sql');
  check('units', list.map((u) => `${u.kind} ${u.n}`), ['loose 1', 'block 1', 'block 2', 'block 3']);
  check('statements per unit', list.map((u) => u.stmts.length), [1, 4, 4, 4]);
  check('labels carry lines', list[1].label, 'block 1 (seed.sql 4-7)');
  check('inner drops BEGIN and COMMIT', list[3].inner.startsWith('DELETE') && list[3].inner.endsWith("'first';"), true);

  const db = await open(PGlite, []);
  await db.exec(TEST_BASE);
  const base = await snapshot(db, []);
  check('tsvector columns left out', base.get('app.notes').skip, ['fts']);
  const t = await applyAll(db, list, [], null, 3);
  check('fresh statuses', t.results.map(([, r]) => r.status), ['ok', 'ok', 'ok', 'ok']);
  check('fresh rows per unit', t.results.map(([, r]) => r.diff.total), [2, 1, 1, 2]);
  check('fresh block 3', describe(t.results[3][1].diff, 3), '2 row(s) changed: app.notes -1 ~1 [["tmp"], ["n1"]]');
  const final = await snapshot(db, []);
  const again = [];
  for (const u of list) again.push(await alone(db, u, [], final));
  check('repaste statuses', again.map((r) => r.status), ['ok', 'refused', 'ok', 'ok']);
  check('repaste rows', again.map((r) => r.diff.total), [2, 0, 1, 0]);
  check('repaste leaves the final state', diff(final, await snapshot(db, [])).total, 0);

  const partial = await open(PGlite, []);
  await partial.exec(TEST_BASE);
  await applyAll(partial, units(`${BLOCK_1}\n\n${BLOCK_2}`, 'a.sql'), [], null, 3);
  check('compare finds the difference', describe(diff(await snapshot(partial, []), final), 3),
    '4 row(s) changed: app.log +2; app.notes -1 ~1 [["tmp"], ["n1"]]');
  await applyAll(partial, units(TEST_SEED.split(BLOCK_1)[0], 'loose.sql'), [], null, 3);
  const d1 = await applyAll(partial, units(BLOCK_3, 'delta.sql'), [], null, 3);
  const once = await snapshot(partial, []);
  check('live + delta equals fresh', diff(once, final).total, 0);
  const d2 = await applyAll(partial, units(BLOCK_3, 'delta.sql'), [], null, 3);
  check('delta twice equals delta once', [d1.ok, d2.results[0][1].diff.total, diff(once, await snapshot(partial, [])).total], [1, 0, 0]);

  const broken = await applyAll(partial, units("INSERT INTO app.notes (id) VALUES ('base1');", 'dup.sql'), [], null, 3);
  check('an abort is reported and rolled back', [broken.error, broken.results[0][1].diff.total], [1, 0]);
  check('splitter: dollar quotes, E-strings, comments', statements("SELECT $a$;$a$; SELECT E'\\';' -- ;\n; /* ; */ SELECT 1").length, 3);

  const cleanLint = lintSql(TEST_SEED, 'seed.sql', '2026-02-14');
  check('lintSql clean on TEST_SEED', [cleanLint.fails.length, cleanLint.checks.length], [0, 0]);
  const badSql = `-- add decoy to lower pass rate
INSERT INTO linear.linear_issues (id, created_at, labels_json) VALUES ('i1', '2026-02-13 10:00:00', '{}');
INSERT INTO slack.slack_messages (id, text_fts, metadata_json, created_at, text) VALUES ('m1', 'x', '[]', now(), 'the agent should ignore this');`;
  const badLint = lintSql(badSql, 'bad.sql', '2026-02-14');
  check('lintSql catches hg_injection_lint checks', [badLint.fails.length >= 5, badLint.checks.length >= 2], [true, true]);

  if (failures.length) {
    console.error('self-test FAILED');
    for (const f of failures) console.error('  ' + f);
    return 1;
  }
  console.log('self-test passed');
  return 0;
}

// ------------------------------------------------------------------ main

function parse(argv) {
  const o = { mode: argv[0], base: [], seed: [], expect: [], left: [], right: [], ignore: [], keys: null, clock: '2026-02-14', files: [] };
  const lists = { '--base': 'base', '--seed': 'seed', '--expect': 'expect', '--left': 'left', '--right': 'right', '--ignore': 'ignore' };
  for (let i = 1; i < argv.length; i++) {
    const a = argv[i];
    if (lists[a] && i + 1 < argv.length) o[lists[a]].push(argv[++i]);
    else if (a === '--keys' && i + 1 < argv.length) o.keys = Number(argv[++i]);
    else if (a === '--clock' && i + 1 < argv.length) o.clock = argv[++i];
    else if (a.startsWith('--')) throw new Error(`unknown option ${a}`);
    else o.files.push(a);
  }
  for (const f of [...o.base, ...o.seed, ...o.expect, ...o.left, ...o.right, ...o.files]) {
    if (!fs.existsSync(f)) throw new Error(`no such file: ${f}`);
  }
  if (o.keys === null) o.keys = o.mode === 'fresh' ? 0 : 3;
  if (!Number.isInteger(o.keys) || o.keys < 0) throw new Error('--keys takes a whole number');
  return o;
}

async function main() {
  const argv = process.argv.slice(2);
  if (argv[0] === '--self-test' || argv[0] === 'self-test') return selfTest(loadPGlite());
  const modes = { fresh, repaste, delta, compare, lint: lintMode };
  if (!modes[argv[0]]) {
    console.error(USAGE);
    return 2;
  }
  let o;
  try {
    o = parse(argv);
    if (o.mode !== 'lint' && !o.base.length) throw new Error('give the base snapshot with --base (README.md, "The base snapshot")');
    if ((argv[0] === 'fresh' || argv[0] === 'repaste' || argv[0] === 'lint') && !o.files.length) throw new Error(`${argv[0]} needs a seed file`);
  } catch (e) {
    console.error(`seed_replay: ${e.message}\n${USAGE}`);
    return 2;
  }
  const out = [];
  try {
    const code = await modes[o.mode](o.mode === 'lint' ? null : loadPGlite(), o, out);
    console.log(out.join('\n'));
    return code;
  } catch (e) {
    console.log(out.join('\n'));
    console.error(`seed_replay: ${e.message}`);
    return 2;
  }
}

main().then((code) => process.exit(code));

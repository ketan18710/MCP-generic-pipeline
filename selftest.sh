#!/bin/bash
# One command to audit the repo: core self-tests, the bank, and each pack's own checks.
set -u
cd "$(dirname "$0")"
# Guard (2026-12-08): this script runs every pack's tests, HarmonyGames' included, against the shared cluster
# ~/.hg_localdb, and drops the test databases it finds at the end. It runs only when asked for by name.
if [ "${EP_SELFTEST_OK:-}" != 1 ]; then
  echo "selftest.sh: refused. It runs every pack's tests, HarmonyGames' included, on ~/.hg_localdb. Run a pack's own"
  echo "tests instead, or run it anyway with: EP_SELFTEST_OK=1 ./selftest.sh"; exit 2
fi
fail=0
# Databases the tests create (HarmonyGames' verify-seed caches seeded copies) are dropped at the end: one permanent
# database per universe (BOOTSTRAP.md hard rules).
PGB=/opt/homebrew/opt/postgresql@16/bin
dbs() { [ -x "$PGB/psql" ] && PGHOST=~/.hg_localdb/sock PGPORT=54316 PGUSER=postgres "$PGB/psql" -Atc "select datname from pg_database where not datistemplate" 2>/dev/null | sort; }
before=$(dbs)
run() { printf "%-58s" "$1"; out=$(eval "$2" 2>&1); if echo "$out" | grep -q -E "$3"; then echo PASS; else echo FAIL; echo "$out" | tail -3 | sed 's/^/    /'; fail=1; fi; }
run "core/engine/gates.py --self-test" "python3 core/engine/gates.py --self-test" "self-test: PASS"
run "core/engine/versions.py --self-test" "python3 core/engine/versions.py --self-test" "self-test: PASS"
run "core/checks/design_check.py --self-test" "python3 core/checks/design_check.py --self-test" "self-test: PASS"
run "core/checks/pack_check.py --self-test" "python3 core/checks/pack_check.py --self-test" "self-test: PASS"
run "core/checks/inventory.py --self-test" "python3 core/checks/inventory.py --self-test" "self-test: PASS"
run "core/bank/bank_tool.py --self-test" "python3 core/bank/bank_tool.py --self-test" "SELF-TEST PASS"
run "core/bank/bank_tool.py validate" "python3 core/bank/bank_tool.py validate" "0 ERROR"
run "core/sim compiles on python3.9" "/usr/bin/python3 -m py_compile core/sim/*.py && echo ok" "^ok"
for p in packs/*/; do
  p=${p%/}; [ "$(basename $p)" = "_template" ] && continue
  run "$p: pack_check" "python3 core/checks/pack_check.py $p" "PACK CHECK: PASS"
  run "$p: server lists its tools" "EP_PACK=\"$PWD/$p\" /usr/bin/python3 -c 'import sys; sys.path.insert(0,\"core/sim\"); import server; print(len(server.tool_list()), \"tools\")'" "[0-9]+ tools"
done
run "packs/_template: project.json and gates.json parse" "python3 -c 'import json; json.load(open(\"packs/_template/project.json\")); json.load(open(\"packs/_template/gates.json\")); print(\"ok\")'" "^ok"
run "packs/harmonygames: gate must-fail + verifier tests" "cd packs/harmonygames && python3 -m unittest tools.tests.test_gate_mustfail tools.tests.test_verifier tests.test_hgq" "^OK"
run "packs/harmonygames: rubric_lint --self-test" "cd packs/harmonygames && python3 tools/rubric_lint.py --self-test" "SELF-TEST PASS"
# Safety (2026-11-18 incident: the cluster was down at the start, so `before` was empty and every database was
# dropped). Drop only when the cluster answered at the start, and only names that tests create: seeded copies
# (<base>_s<sha8>) and rollout or template copies (eprun_*, eptpl_*). Never a base database, never `postgres`.
if [ -z "$before" ]; then
  echo "test-database cleanup skipped: the cluster was not reachable when selftest started"
else
  new=$(comm -13 <(echo "$before") <(dbs) | grep -E '(_s[0-9a-f]{8}$|^eprun_|^eptpl_)' || true)
  for d in $new; do PGHOST=~/.hg_localdb/sock PGPORT=54316 PGUSER=postgres "$PGB/dropdb" "$d" && echo "dropped test database $d"; done
fi
echo; [ $fail = 0 ] && echo "SELFTEST: PASS" || echo "SELFTEST: FAIL"
exit $fail

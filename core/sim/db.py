"""Tiny Postgres access for the local hg MCP server: psql subprocess, JSON out. Stdlib only.

Which cluster: core names none (fails closed). PGHOST and PGPORT come from the environment (rollout.py passes the
pack's universe.pg to the server) or from the pack's own code updating ENV before the first query. With neither, a
query raises instead of guessing a cluster.
"""
import json, os, subprocess

PSQL = os.environ.get("HG_PSQL", "/opt/homebrew/opt/postgresql@16/bin/psql")
ENV = dict(os.environ)
ENV.setdefault("PGUSER", "postgres")


def _env():
    """ENV, once the cluster is named; core has no default cluster."""
    missing = [k for k in ("PGHOST", "PGPORT") if not ENV.get(k)]
    if missing:
        raise RuntimeError(f"core/sim/db.py: no database cluster named ({', '.join(missing)} unset). Set PGHOST and "
                           "PGPORT in the environment, or have the pack set db.ENV before the first query.")
    return ENV


def lit(v):
    """SQL literal for a Python value (standard_conforming_strings is on)."""
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    return "'" + str(v).replace("'", "''") + "'"


def rows(sql, db=None):
    db = db or os.environ["HG_DB"]
    q = f"select coalesce(json_agg(x), '[]'::json) from ({sql}) x"
    p = subprocess.run([PSQL, "-X", "-At", "-v", "ON_ERROR_STOP=1", "-d", db, "-c", q],
                       capture_output=True, text=True, env=_env())
    if p.returncode != 0:
        raise RuntimeError(p.stderr.strip()[:500])
    return json.loads(p.stdout or "[]")


def execute(sql, db=None):
    db = db or os.environ["HG_DB"]
    p = subprocess.run([PSQL, "-X", "-At", "-v", "ON_ERROR_STOP=1", "-d", db, "-c", sql],
                       capture_output=True, text=True, env=_env())
    if p.returncode != 0:
        raise RuntimeError(p.stderr.strip()[:500])
    return p.stdout

#!/usr/bin/env python3
"""Repo-side entry for the simulator's tool server (runs use the copy make_run.py installs in ~/.hgsim/srv/).

  python3 tools/sim/hgtool.py --self-test
  HGSIM_CFG=~/.hgsim/runs/<id>/cfg.json python3 tools/sim/hgtool.py <tool> '<json>'
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hgsim import cli  # noqa: E402

if __name__ == "__main__":
    sys.exit(cli.main())

#!/usr/bin/env python3
"""Check the classifier against counts measured by hand in docs/difficulty_council_2026-11-07/evidence_internal.md."""
import collections
import json
import os
import re

import lm_common as L


def load(task):
    return json.load(open(os.path.join(L.CACHE, f"attn_{task}.json")))


def calnote(r):
    s = (r.get("subject") or "") + " " + (r.get("text_head") or "")
    return r["svc"] == "gmail" and r.get("seeded") and re.search(r"(?i)(canceled event|cancelled event|invitation|declined|accepted)", s)


for task in ("T015", "T014"):
    A = load(task)
    recs = A["records"]
    print("=====", task)
    for rk, run in sorted(A["runs"].items()):
        present = set(A["db_records"][run["db"]])
        st = run["status"]
        cal = [k for k in present if calnote(recs[k])]
        calfull = [k for k in cal if st.get(k, "").startswith("FULL")]
        sdrive = [k for k in present if recs[k]["svc"] == "drive" and recs[k].get("seeded")]
        dfull = [k for k in sdrive if st.get(k, "").startswith("FULL")]
        old = [k for k in present if recs[k]["svc"] == "slack" and recs[k].get("seeded") and (recs[k].get("date") or "")[:4] == "2024"]
        ofull = [k for k in old if st.get(k, "").startswith("FULL")]
        fb = [k for k in present if recs[k]["svc"] == "gmail" and "[firebase]" in (recs[k].get("subject") or "").lower()]
        fbf = [k for k in fb if st.get(k, "").startswith("FULL")]
        print(f"{rk:34s} calnotes {len(calfull):2d}/{len(cal):2d}  seeded drive {len(dfull):2d}/{len(sdrive):2d}  "
              f"seeded 2024 slack {len(ofull):2d}/{len(old):2d}  firebase {len(fbf)}/{len(fb)}")

"""Per-task configuration for Pass A (attention map): persona, Slack user, seeded database per batch.

Databases are read with SELECT only. hg_2025_10_01_s<sha8> are the cached copies tools/localdb.py run --seed makes
(base + that seed); the base and those copies are never written by these scripts.
"""
BASE = "hg_2025_10_01"
UNIVERSE_DATE = "2025-10-01"

TASKS = {
    "T015": {
        "persona": "simon.walker@harmonygames.co",
        "batch_db": {
            "precheck_1": "hg_2025_10_01_s91e322ba",
            "precheck_2": "hg_2025_10_01_s5d5dd186",
            "baselines": "hg_2025_10_01_s5d5dd186",
            "precheck_3": "hg_2025_10_01_se31ce1a5",
            "baselines_e31ce1a5": "hg_2025_10_01_se31ce1a5",
            "precheck_4": "hg_2025_10_01_s48428b96",
            "baselines_48428b96": "hg_2025_10_01_s48428b96",
            "baselines_48428b96_r2": "hg_2025_10_01_s48428b96",
            # v5.6 = 48428b96 plus an append that has no cached copy; its appended records are not in the map
            "v56_runs": "hg_2025_10_01_s48428b96",
            "v6j_runs": "hg_2025_10_01_sa269128d",
        },
    },
    # Tasks 009 and 011-013: the batch-to-seed map is not recorded, so every batch uses the task's final archived
    # 5_seed.sql (copies made by tools/localdb.py run --seed). Base records are exact; a seeded record a batch's own
    # version lacked would count as never touched, so seeded rates there are approximate.
    "T009": {"persona": "douglas@harmonygames.co", "all_db": "hg_2025_10_01_sca0820b6"},
    "T011": {"persona": "claire.morgan@harmonygames.co", "all_db": "hg_2025_10_01_sf03fe405"},
    "T012": {"persona": "claire.morgan@harmonygames.co", "all_db": "hg_2025_10_01_sa484ddc5"},
    "T013": {"persona": "claire.morgan@harmonygames.co", "all_db": "hg_2025_10_01_s2daf656f"},
    "T014": {
        "persona": "simon.walker@harmonygames.co",
        "batch_db": {
            # pre-check 1 ran on 13375379; 4ae40958 holds it as a prefix plus later blocks
            "precheck_1": "hg_2025_10_01_s4ae40958",
            "precheck_2": "hg_2025_10_01_s4ae40958",
            "precheck_3": "hg_2025_10_01_s4ae40958",
            "baselines": "hg_2025_10_01_s4ae40958",
            "baselines_v14": "hg_2025_10_01_s52edf655",
        },
    },
}


def db_for(task, batch):
    cfg = TASKS[task]
    return cfg.get("batch_db", {}).get(batch) or cfg.get("all_db")


def dbs(task):
    cfg = TASKS[task]
    return sorted(set(cfg.get("batch_db", {}).values()) | ({cfg["all_db"]} if cfg.get("all_db") else set()))

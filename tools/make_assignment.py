"""Make the fixed random assignments for the experiment (run once; output is committed).

1. data/assignment.csv: for each game, 3 of the 6 human participants (P01-P06) are
   drawn at random to play the ORIGINAL version first; the other 3 play the MODIFIED
   version first.
2. data/ai_run_order.csv: the 40 AI trials (4 games x 2 versions x 5 trials) in a
   shuffled order, so the original and modified trials are interleaved in time.

Usage:  python3 tools/make_assignment.py        (seed 161, the course number)
"""
import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = 161
PARTICIPANTS = [f"P{i:02d}" for i in range(1, 7)]
AI_TRIALS_PER_VERSION = 5


def main():
    cfg = json.loads((ROOT / "config" / "site.json").read_text())
    rng = random.Random(SEED)

    rows = []
    for game in cfg["games"]:
        original_first = set(rng.sample(PARTICIPANTS, 3))
        for pid in PARTICIPANTS:
            first, second = ("original", "modified") if pid in original_first else ("modified", "original")
            rows.append({"participant_id": pid, "game": game["id"],
                         "first_version": first, "second_version": second,
                         "first_code": game["codes"][first], "second_code": game["codes"][second]})
    rows.sort(key=lambda r: (r["participant_id"], [g["id"] for g in cfg["games"]].index(r["game"])))
    with open(ROOT / "data" / "assignment.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    slots = [(game, version) for game in cfg["games"] for version in ("original", "modified")
             for _ in range(AI_TRIALS_PER_VERSION)]
    rng.shuffle(slots)
    trials, seen = [], {}
    for i, (game, version) in enumerate(slots, 1):
        key = (game["id"], version)
        seen[key] = seen.get(key, 0) + 1          # trials are numbered in the order they are run
        code = game["codes"][version]
        trials.append({"run_order": i, "game": game["id"], "version": version,
                       "trial": f"Trial {seen[key]}",
                       "session_id": f"{game['id']}-{code}-T{seen[key]}",
                       "url": f"{cfg['base_url']}v/{game['id']}/{code}/?s={game['id']}-{code}-T{seen[key]}"})
    with open(ROOT / "data" / "ai_run_order.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["run_order", "session_id", "game", "version", "trial", "url"])
        w.writeheader()
        w.writerows(trials)
    print(f"wrote {len(rows)} assignment rows and {len(trials)} AI trials (seed {SEED})")


if __name__ == "__main__":
    main()

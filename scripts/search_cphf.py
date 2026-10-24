"""Search for small (S)CPHFs that would reproduce table entries in the target slices exactly.

Each target is (t, q, k, n, sherwood) with the table row it would give: N = n(q^t - q) + q for an
SCPHF, N = n(q^t - 1) + 1 for a CPHF. Found ingredients are written to data/ingredients/<name>.json
(with seed and search settings) and then picked up by scripts/reproduce_phase2.py. Every attempt is
appended to docs/phase-2/cphf_search_log.csv, including failures.

Usage: python scripts/search_cphf.py [--minutes M] [--seeds S] [name ...]
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ca.constructions.cphf import uncovered_sets  # noqa: E402
from ca.search.cphf_search import search  # noqa: E402

TARGETS = {
    # name: (t, q, k, n, sherwood, table row it would reproduce)
    "scphf_t3_q5_k24": (3, 5, 24, 2, True, "CAN(3,24,5) <= 245, SCPHF (Sherwood-Martirosyan-Colbourn)"),
    "scphf_t4_q3_k11": (4, 3, 11, 2, True, "CAN(4,11,3) <= 159, CPHF 3-stage (TJ-IM)"),
    "scphf_t4_q4_k17": (4, 4, 17, 2, True, "CAN(4,17,4) <= 508, CPHF 3-stage (IM-TJ-AJ-AG)"),
    "scphf_t4_q5_k16": (4, 5, 16, 2, True, "CAN(4,16,5) <= 1245, Restricted CPHF SA (TJ-IM)"),
    "cphf_t4_q5_k20": (4, 5, 20, 2, False, "CAN(4,20,5) <= 1249, Restricted CPHF SA (TJ-IM)"),
}
INGREDIENTS = ROOT / "data" / "ingredients"
LOG = ROOT / "docs" / "phase-2" / "cphf_search_log.csv"


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=10.0)
    p.add_argument("--seeds", type=int, default=2)
    p.add_argument("names", nargs="*")
    args = p.parse_args()
    LOG.parent.mkdir(parents=True, exist_ok=True)
    new_log = not LOG.exists()
    with open(LOG, "a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        if new_log:
            w.writerow(["date", "name", "t", "q", "k", "n", "form", "seed", "minutes", "steps",
                        "found", "uncovered_end", "best_uncovered", "target_row"])
        for name, (t, q, k, n, sherwood, row) in TARGETS.items():
            if args.names and name not in args.names:
                continue
            for seed in range(args.seeds):
                r = search(q, t, k, n, sherwood=sherwood, seed=seed, time_limit=60 * args.minutes)
                found = r.H is not None and not uncovered_sets(r.H, q)
                w.writerow([dt.date.today().isoformat(), name, t, q, k, n, "SCPHF" if sherwood else "CPHF",
                            seed, args.minutes, r.steps, found, r.uncovered, r.best_uncovered, row])
                fh.flush()
                print(f"{name} seed={seed}: found={found} best_uncovered={r.best_uncovered} "
                      f"steps={r.steps} {r.seconds:.0f}s", flush=True)
                if found:
                    INGREDIENTS.mkdir(parents=True, exist_ok=True)
                    meta = {"t": t, "q": q, "k": k, "n": n, "sherwood": sherwood, "seed": seed,
                            "search": f"ca.search.cphf_search.search (simulated annealing), {args.minutes} min limit",
                            "target_row": row, "cphf": r.H.tolist()}
                    (INGREDIENTS / f"{name}.json").write_text(json.dumps(meta) + "\n", encoding="utf-8")
                    break
    return 0


if __name__ == "__main__":
    sys.exit(main())

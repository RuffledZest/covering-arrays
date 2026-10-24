"""Phase 4, target A: exhaustive one-starter cyclic search (v = 3, t = 3), with a human-gate stop.

For each n and variant (A: k = n, N = 3n + 3; B: k = n + 1, N = 3n + 3), run the C kernel
build/cyclic_starter (WSL build of ca/search/cyclic_starter.c) over all 3^(n-1) starters with x_0 = 0.
Every run is appended to docs/phase-4/runs.csv. For each solution count > 0 the first starter is built
and checked with our verifier. If N would beat the snapshot's best for that k, the script STOPS
(CLAUDE.md §12 human gate) before doing anything else with it.

Budget: 30 minutes for target A (docs/phase-4/plan.md). Usage: python scripts/search_cyclic_starters.py N_FROM N_TO
"""

from __future__ import annotations

import csv
import datetime as dt
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ca.constructions.cyclic_starter import cyclic_starter_array  # noqa: E402
from ca.records import best_known  # noqa: E402
from ca.verify import cbackend, verify  # noqa: E402

RUNS = ROOT / "docs" / "phase-4" / "runs.csv"
KERNEL = ROOT / "build" / "cyclic_starter"
BUDGET_S = 30 * 60
FIELDS = ["date", "target", "method", "params", "budget_min", "seconds", "result", "N", "k", "table_N", "note"]


def log(row: dict) -> None:
    new = not RUNS.exists()
    with open(RUNS, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        if new:
            w.writeheader()
        w.writerow(row)


def main() -> int:
    n_from, n_to = int(sys.argv[1]), int(sys.argv[2])
    start = time.perf_counter()
    for n in range(n_from, n_to + 1):
        for variant in ("A", "B"):
            if time.perf_counter() - start > BUDGET_S:
                print("budget reached", flush=True)
                return 3
            k = n if variant == "A" else n + 1
            N = 3 * n + 3
            t0 = time.perf_counter()
            out = subprocess.run(["wsl", "-e", cbackend.to_wsl_path(KERNEL), variant, str(n), "5"],
                                 capture_output=True, text=True, check=True).stdout.split()
            secs = time.perf_counter() - t0
            count = int(out[out.index("count") + 1])
            starters = [out[i + 1] for i, tok in enumerate(out) if tok == "found"]
            table = best_known(3, k, 3)
            note = ""
            if count:
                a = cyclic_starter_array(starters[0], 3, variant)
                note = f"first starter {starters[0]}; ours verify={verify(a, 3, 3).ok}"
            result = f"{count} starters" if count else "none (exhaustive)"
            log({"date": dt.date.today().isoformat(), "target": "A", "method": f"exhaustive cyclic starter {variant}",
                 "params": f"v=3 t=3 n={n}", "budget_min": 30, "seconds": round(secs, 1), "result": result,
                 "N": N, "k": k, "table_N": table.N if table else "", "note": note})
            print(f"{variant} n={n}: k={k} N={N} table={table.N if table else None} -> {result} ({secs:.0f}s) {note}",
                  flush=True)
            if count and table and N < table.N:
                print("HUMAN GATE: this would beat a table entry. Stopping before any further step.", flush=True)
                return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

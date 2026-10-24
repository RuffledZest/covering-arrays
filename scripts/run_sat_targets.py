"""Phase 4, targets B-E: SAT search for the doubling targets' ingredient arrays.

Targets and budgets are fixed in docs/phase-4/plan.md (written before running). Each run is appended to
docs/phase-4/runs.csv. A SAT result is checked with our verifier. If it would beat the snapshot's best
for that (t, k, v), the script STOPS (CLAUDE.md §12 human gate; owner's rule for Phase 4) before saving or
doing anything else with it. Matching results are saved to arrays/ with provenance.

Usage: python scripts/run_sat_targets.py [target ids...]   (default: B1 B2 C1 C2 D1 D2)
"""

from __future__ import annotations

import csv
import datetime as dt
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ca.provenance import save  # noqa: E402
from ca.records import best_known  # noqa: E402
from ca.search.sat_ca import solve  # noqa: E402
from ca.verify import verify  # noqa: E402

RUNS = ROOT / "docs" / "phase-4" / "runs.csv"
FIELDS = ["date", "target", "method", "params", "budget_min", "seconds", "result", "N", "k", "table_N", "note"]
# id: (N, t, k, v, budget minutes, kind)
TARGETS = {
    "B1": (15, 2, 20, 3, 10, "match"),
    "B2": (14, 2, 11, 3, 20, "improve"),
    "C1": (41, 2, 6, 6, 15, "match"),
    "C2": (40, 2, 6, 6, 20, "improve"),
    "D1": (48, 2, 10, 6, 15, "match"),
    "D2": (47, 2, 10, 6, 20, "improve"),
    "E1": (45, 3, 14, 3, 20, "match (only if A had not given it)"),
}


def log(row: dict) -> None:
    new = not RUNS.exists()
    with open(RUNS, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        if new:
            w.writeheader()
        w.writerow(row)


def main(ids: list[str]) -> int:
    # E1 is skipped by default: target A already built CA(45; 3, 14, 3) (plan: "only if A does not")
    for tid in ids or ["B1", "B2", "C1", "C2", "D1", "D2"]:
        N, t, k, v, budget, kind = TARGETS[tid]
        table = best_known(t, k, v)
        res = solve(N, t, k, v, budget_s=60 * budget)
        note = f"{kind}; vars={res.n_vars} clauses={res.n_clauses}"
        if res.status == "SAT":
            ok = verify(res.array, t, v).ok
            note += f"; ours verify={ok}"
        log({"date": dt.date.today().isoformat(), "target": tid, "method": "SAT (CaDiCaL 1.5.3 via python-sat)",
             "params": f"N={N} t={t} k={k} v={v}, symmetry breaking", "budget_min": budget,
             "seconds": round(res.seconds, 1), "result": res.status, "N": N, "k": k,
             "table_N": table.N if table else "", "note": note})
        print(f"{tid}: CA({N}; {t}, {k}, {v}) -> {res.status} in {res.seconds:.0f}s (budget {budget} min); "
              f"table {table.N if table else None}; {note}", flush=True)
        if res.status == "SAT" and table and N < table.N:
            print("HUMAN GATE: this would beat a table entry. Stopping before any further step.", flush=True)
            return 2
        if res.status == "SAT" and ok:
            rec = save(res.array, t, v, name=f"sat_{tid}_CA{N}_{t}_{k}_{v}", construction="SAT search",
                       params={"N": N, "t": t, "k": k, "v": v, "solver": "cadical153", "symmetry": True},
                       references=["Phase 4 SAT search (ca/search/sat_ca.py); AI-assisted (Claude)"])
            print(f"   saved, verified={rec['verified']}, {rec['snapshot']['status']}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

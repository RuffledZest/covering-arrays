"""Phase 4, targets B-E: SAT search for the doubling targets' ingredient arrays.

Targets and budgets are fixed in docs/phase-4/plan.md (written before running). Each run is appended to
docs/phase-4/runs.csv. A SAT result is checked with our verifier. If it would beat the snapshot's best
for that (t, k, v), the script STOPS (docs/METHOD.md §12 human gate; owner's rule for Phase 4) before saving or
doing anything else with it (the array is only written to build/gate/ so it is not lost). Matching results
are saved to arrays/ with provenance.

Budgets are HARD wall-clock stops (`solve_hard`: the run is a child process, killed at its deadline). Each
run's deadline is min(run start + its own budget, group start + the group's total budget), where a group is
a plan target (B, C, D, E). Time spent encoding and starting processes counts. A run whose group budget is
already used up is logged as "not run". Within one invocation a run or group cannot overrun its budget, up to
the time to kill a process. Across invocations nothing is enforced: each call starts its groups' budgets
afresh, so a rerun after a manual stop must account for the time already used (runs.csv records it).
Each solver child also starts a watchdog process that kills it 5 s after its deadline, so stopping the runner
by hand cannot leave a solver running.

Usage: python scripts/run_sat_targets.py [group or run ids...]   (default: B C D)
"""

from __future__ import annotations

import csv
import datetime as dt
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ca.provenance import save  # noqa: E402
from ca.records import best_known  # noqa: E402
from ca.search.sat_ca import solve_hard  # noqa: E402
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
# Plan target -> total budget in minutes (the sum of its runs' budgets in docs/phase-4/plan.md).
GROUPS = {"B": 30, "C": 35, "D": 35, "E": 20}


def log(row: dict) -> None:
    new = not RUNS.exists()
    with open(RUNS, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        if new:
            w.writeheader()
        w.writerow(row)


def runs_for(ids: list[str]) -> list[tuple[str, list[str]]]:
    """Expand ids (groups like "B" or runs like "B2") into [(group, [run ids])] in the order given."""
    out: list[tuple[str, list[str]]] = []
    for i in ids:
        g = i[0]
        rids = sorted(r for r in TARGETS if r[0] == g) if i in GROUPS else [i]
        if out and out[-1][0] == g:
            out[-1][1].extend(rids)
        else:
            out.append((g, rids))
    return out


def main(ids: list[str]) -> int:
    # E is skipped by default: target A already built CA(45; 3, 14, 3) (plan: "only if A does not")
    for group, rids in runs_for(ids or ["B", "C", "D"]):
        g_deadline = time.time() + 60 * GROUPS[group]
        print(f"== target {group}: {rids}, total budget {GROUPS[group]} min (hard stop)", flush=True)
        for tid in rids:
            N, t, k, v, budget, kind = TARGETS[tid]
            table = best_known(t, k, v)
            row = {"date": dt.date.today().isoformat(), "target": tid,
                   "method": "SAT (CaDiCaL 1.5.3 via python-sat), hard stop",
                   "params": f"N={N} t={t} k={k} v={v}, symmetry breaking", "budget_min": budget, "N": N, "k": k,
                   "table_N": table.N if table else ""}
            deadline = min(time.time() + 60 * budget, g_deadline)
            if deadline <= time.time():
                log(row | {"seconds": 0, "result": "not run", "note": f"{kind}; group {group} budget used up"})
                print(f"{tid}: not run, group {group} budget used up", flush=True)
                continue
            res = solve_hard(N, t, k, v, deadline)
            note = f"{kind}; vars={res.n_vars} clauses={res.n_clauses}"
            if res.n_vars < 0:
                note = f"{kind}; killed at hard deadline"
            ok = False
            if res.status == "SAT":
                ok = verify(res.array, t, v).ok
                note += f"; ours verify={ok}"
            log(row | {"seconds": round(res.seconds, 1), "result": res.status, "note": note})
            print(f"{tid}: CA({N}; {t}, {k}, {v}) -> {res.status} in {res.seconds:.0f}s (budget {budget} min); "
                  f"table {table.N if table else None}; {note}", flush=True)
            if res.status == "SAT" and table and N < table.N:
                gate = ROOT / "build" / "gate"
                gate.mkdir(parents=True, exist_ok=True)
                out = gate / f"sat_{tid}_CA{N}_{t}_{k}_{v}.txt"
                out.write_text("".join(" ".join(map(str, r)) + "\n" for r in res.array.tolist()), encoding="utf-8")
                print(f"HUMAN GATE: this would beat a table entry. Array written to {out}; stopping.", flush=True)
                return 2
            if res.status == "SAT" and ok:
                rec = save(res.array, t, v, name=f"sat_{tid}_CA{N}_{t}_{k}_{v}", construction="SAT search",
                           params={"N": N, "t": t, "k": k, "v": v, "solver": "cadical153", "symmetry": True},
                           references=["Phase 4 SAT search (ca/search/sat_ca.py); AI-assisted (Claude)"])
                print(f"   saved, verified={rec['verified']}, {rec['snapshot']['status']}", flush=True)
        left = g_deadline - time.time()
        print(f"== target {group} done, {max(0, left) / 60:.1f} min of budget unused", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

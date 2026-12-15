"""Phase 5a: orbit-starter SAT search over the target lists (docs/phase-5a/plan.md).

Every instance is an orbit-starter form (ca/constructions/orbit_starter.py) with N <= the current best for its k
(the better of the Nov 2024 snapshot and Smolen's table, ca.records.current_best). Instances run in parallel
child processes (ca/search/hardstop.py) with HARD stops:
- each instance is killed at min(its start + PER_INSTANCE_S, target start + the target's total budget);
- at the target's deadline every running instance is killed, and the ones not started are logged "not run";
- each child also has a watchdog process, so stopping this script by hand cannot leave solvers running.
Budgets are per invocation; runs.csv records what was used.

Memory: the running instances' clauses must sum to at most MEM_CLAUSES (~125 bytes per clause in CaDiCaL), and
an instance above INSTANCE_CLAUSES is logged "skipped: too large".

Results:
- SAT with N == current best: verified, saved to arrays/ with provenance as "matched".
- SAT with N < current best, or below the published table (e.g. equal to our own candidate): HUMAN GATE (docs/METHOD.md §12). Every job is killed, the starters and array are
  written to build/gate/, and the script stops (exit 2) before anything else.
- UNSAT: no array of this form exists (docs/proofs/orbit-starter.md, normalisation N2 only).
- UNKNOWN: killed at the deadline.

Usage: python scripts/run_orbit_targets.py TARGET [TARGET ...]
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ca.constructions.orbit_starter import build  # noqa: E402
from ca.provenance import array_text, save  # noqa: E402
from ca.records import current_best  # noqa: E402
from ca.search import hardstop  # noqa: E402
from ca.search.orbit_sat import _solve_kw  # noqa: E402
from ca.search.orbit_targets import RERUNS, instances  # noqa: E402
from ca.verify import verify  # noqa: E402

RUNS = ROOT / "docs" / "phase-5a" / "runs.csv"
RUNS_5B = ROOT / "docs" / "phase-5b" / "runs.csv"
FIELDS = ["date", "target", "form", "t", "v", "k", "N", "best_N", "best_source", "kind", "vars", "clauses",
          "cap_s", "seconds", "result", "note"]
WORKERS = 3
MEM_CLAUSES = 8_000_000
INSTANCE_CLAUSES = 6_000_000
# target -> (total budget in minutes, per-instance cap in seconds). Must equal docs/phase-5a/plan.md.
BUDGETS = {
    "T1": (45, 120), "T1b": (20, 120),
    "T2-v4-s1": (15, 180), "T2-v5-s1": (15, 180), "T2-v6-s1": (15, 300),
    "T2-v4-s2": (20, 180), "T2-v5-s2": (20, 180), "T2-v6-s2": (20, 300),
    "T3": (20, 60),
    "R1": (60, 120),  # Phase 5b rerun of T1 / T1b "not run" forms, smallest first (docs/phase-5b/plan.md)
}
SOLVER = "cadical153"


def log(row: dict) -> None:
    runs = RUNS_5B if row["target"] in RERUNS else RUNS
    runs.parent.mkdir(parents=True, exist_ok=True)
    new = not runs.exists()
    with open(runs, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        if new:
            w.writeheader()
        w.writerow(row)


def table_n(F) -> int | None:
    best = current_best(F.t, F.k, F.v)
    return best.N if best else None


def base_row(tid, F, best_n, nv, nc, cap, start=None):
    best = current_best(F.t, F.k, F.v)
    source = best.source[:60] if best else ""
    if best is None or best_n < best.N:
        source = f"own candidate CA({best_n}; {F.t}, {F.k}, {F.v})" if best is not None else "no table row"
    when = dt.datetime.fromtimestamp(start or time.time()).isoformat(timespec="seconds")
    return {"date": when, "target": tid, "form": F.label(), "t": F.t, "v": F.v, "k": F.k,
            "N": F.N, "best_N": best_n, "best_source": source,
            "kind": "match" if F.N == best_n else "improve", "vars": nv, "clauses": nc, "cap_s": cap}


def file_name(F) -> str:
    return (f"orbit_t{F.t}_v{F.v}_k{F.k}_N{F.N}_n{F.n}o{F.o}f{F.f}s{F.s}"
            f"{'H' if F.develop else 'h0'}c{int(F.const)}")


def gate(F, starters, a, best_n) -> None:
    out = ROOT / "build" / "gate"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{file_name(F)}.txt").write_text(array_text(a), encoding="utf-8", newline="\n")
    (out / f"{file_name(F)}.json").write_text(json.dumps(
        {"form": F.__dict__, "starters": starters, "N": F.N, "k": F.k, "current_best": best_n}, indent=1),
        encoding="utf-8")
    print(f"HUMAN GATE: {F.label()} gives CA({F.N}; {F.t}, {F.k}, {F.v}) < current best {best_n}. "
          f"Written to {out}. Stopping.", flush=True)


def run_target(tid: str) -> int:
    budget_min, cap = BUDGETS[tid]
    deadline = time.time() + 60 * budget_min
    queue = list(instances(tid))
    running: list[tuple] = []  # (job, F, best_n, nv, nc, start)
    print(f"== {tid}: {len(queue)} instances, budget {budget_min} min, cap {cap} s, {WORKERS} workers", flush=True)
    stats: dict[str, int] = {}

    def finish(row, result, secs, note=""):
        stats[result.split(":")[0]] = stats.get(result.split(":")[0], 0) + 1
        log(row | {"seconds": round(secs, 1), "result": result, "note": note})

    while queue or running:
        # start jobs while there is a worker, memory and time
        while queue and len(running) < WORKERS and time.time() < deadline:
            F, best_n, nv, nc = queue[0]
            if nc > INSTANCE_CLAUSES:
                queue.pop(0)
                finish(base_row(tid, F, best_n, nv, nc, cap), "skipped: too large", 0)
                continue
            if running and sum(r[4] for r in running) + nc > MEM_CLAUSES:
                break
            queue.pop(0)
            start = time.time()
            job = hardstop.start(_solve_kw, (F, {"solver_name": SOLVER}), min(start + cap, deadline))
            running.append((job, F, best_n, nv, nc, start))
        if time.time() >= deadline and queue:
            for F, best_n, nv, nc in queue:
                finish(base_row(tid, F, best_n, nv, nc, cap), "not run: target budget used", 0)
            queue = []
        for item in list(running):
            job, F, best_n, nv, nc, start = item
            out = job.poll()
            if out is None:
                continue
            running.remove(item)
            row = base_row(tid, F, best_n, nv, nc, cap, start)
            st, val = out
            if st == "killed":
                finish(row, "UNKNOWN", job.seconds, "killed at cap" if job.seconds >= cap - 0.5 else "killed at target deadline")
                continue
            if st == "error":
                finish(row, "error", job.seconds, str(val)[:200])
                continue
            status, starters, _, _ = val
            if status == "UNSAT":
                finish(row, "UNSAT", job.seconds)
                continue
            a = build(F, starters[0])
            ok = verify(a, F.t, F.v).ok
            note = "starters " + "|".join("".join(map(str, x)) for x in starters[0]) + f"; ours verify={ok}"
            finish(row, "SAT", job.seconds, note)
            print(f"   SAT {F.label()} k={F.k} N={F.N} best={best_n} verify={ok}", flush=True)
            if not ok:
                continue
            # below the published table (even if it only matches an own candidate): human gate, never "matched"
            if F.N < best_n or (table_n(F) is not None and F.N < table_n(F)):
                for other in running:
                    other[0].kill()
                for oj, oF, ob, onv, onc, ost in running:
                    finish(base_row(tid, oF, ob, onv, onc, cap, ost), "UNKNOWN: killed at gate", oj.seconds)
                for qF, qb, qnv, qnc in queue:
                    finish(base_row(tid, qF, qb, qnv, qnc, cap), "not run: stopped at gate", 0)
                gate(F, starters[0], a, best_n)
                return 2
            rec = save(a, F.t, F.v, name=file_name(F), construction="orbit-starter cyclic array (Phase 5a)",
                       params={"form": F.__dict__, "starters": starters[0], "solver": SOLVER},
                       references=["docs/proofs/orbit-starter.md; Phase 5a SAT search (ca/search/orbit_sat.py); "
                                   "AI-assisted (Claude)"],
                       claim_status=f"matched: N equals the current best {best_n} (snapshot / Smolen 62f5015)")
            print(f"   saved {rec['file']} verifiers={rec['verifiers']['ca-tools'].get('exit')}", flush=True)
        if running:
            running[0][0].conn.poll(0.2)
    print(f"== {tid} done: {stats}", flush=True)
    return 0


def main(ids: list[str]) -> int:
    for tid in ids:
        rc = run_target(tid)
        if rc:
            return rc
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

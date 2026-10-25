"""Phase 5a: re-solve every UNSAT instance in docs/phase-5a/runs.csv with a second, independent SAT solver.

The search used CaDiCaL 1.5.3. UNSAT answers are not proof-checked (no DRAT), so as a cross-check each UNSAT
form is solved again with Glucose 4 (python-sat), hard-stopped at PER_INSTANCE_S. Results go to
docs/phase-5a/unsat_crosscheck.csv. Agreement of two solvers is evidence, not a certificate.
Usage: python scripts/crosscheck_unsat.py
"""

from __future__ import annotations

import csv
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ca.constructions.orbit_starter import Form  # noqa: E402
from ca.search.orbit_sat import solve_form_hard  # noqa: E402

RUNS = ROOT / "docs" / "phase-5a" / "runs.csv"
OUT = ROOT / "docs" / "phase-5a" / "unsat_crosscheck.csv"
SOLVER = "glucose4"
PER_INSTANCE_S = 300
LABEL = re.compile(r"t(\d+) v(\d+) n(\d+) o(\d+) f(\d+) s(\d+) H=(Zv|0) c(\d)")


def form_from_label(label: str) -> Form:
    t, v, n, o, f, s, h, c = LABEL.fullmatch(label).groups()
    return Form(int(t), int(v), int(n), o=int(o), f=int(f), s=int(s), develop=h == "Zv", const=c == "1")


def main() -> int:
    rows = [r for r in csv.DictReader(open(RUNS, encoding="utf-8")) if r["result"] == "UNSAT"]
    disagree = 0
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["target", "form", "k", "N", "cadical153", SOLVER, "seconds"])
        for r in rows:
            F = form_from_label(r["form"])
            assert (F.k, F.N) == (int(r["k"]), int(r["N"]))
            st, _, _, nc, secs = solve_form_hard(F, time.time() + PER_INSTANCE_S, solver_name=SOLVER)
            assert nc in (-1, int(r["clauses"]))
            w.writerow([r["target"], r["form"], F.k, F.N, "UNSAT", st, round(secs, 1)])
            fh.flush()
            disagree += st == "SAT"
            print(r["target"], r["form"], st, round(secs, 1), flush=True)
    print(f"{len(rows)} UNSAT forms re-solved; {disagree} disagreements")
    return 1 if disagree else 0


if __name__ == "__main__":
    sys.exit(main())

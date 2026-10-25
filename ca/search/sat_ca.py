"""SAT search for covering arrays (Phase 4, exploration; needs the `search` extra: python-sat).

Encoding of "a CA(N; t, k, v) exists":
- x[r, c, s] = cell (r, c) holds symbol s; exactly one s per cell (one at-least-one clause plus pairwise
  at-most-one clauses).
- For every t-set C of columns and every tuple T in Z_v^C, an auxiliary y[r, C, T] for each row r implies
  x[r, c, T_c] for all c in C, and the clause OR_r y[r, C, T] says some row shows T on C.

Symmetry breaking (sound: every CA can be brought into this form):
- row 0 is all zeros (permute the symbols of each column independently);
- column 0 is non-decreasing down the rows (permute the rows; ties keep row 0 first since it is 0).

A result is SAT (with an array, which callers must still check with the CA verifiers), UNSAT (no CA of
this size exists: a proof, provided the encoding and symmetry breaking are sound), or UNKNOWN when the time
budget ran out.
"""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from itertools import combinations, product

import numpy as np


@dataclass
class SatResult:
    status: str  # "SAT" | "UNSAT" | "UNKNOWN"
    array: np.ndarray | None
    seconds: float
    n_vars: int
    n_clauses: int


def encode(N: int, t: int, k: int, v: int, symmetry: bool = True):
    def x(r, c, s):
        return 1 + (r * k + c) * v + s

    clauses = []
    for r in range(N):
        for c in range(k):
            clauses.append([x(r, c, s) for s in range(v)])
            for s1 in range(v):
                for s2 in range(s1 + 1, v):
                    clauses.append([-x(r, c, s1), -x(r, c, s2)])
    nxt = N * k * v + 1
    for C in combinations(range(k), t):
        for T in product(range(v), repeat=t):
            ys = []
            for r in range(N):
                y = nxt
                nxt += 1
                ys.append(y)
                for c, s in zip(C, T):
                    clauses.append([-y, x(r, c, s)])
            clauses.append(ys)
    if symmetry:
        for c in range(k):
            clauses.append([x(0, c, 0)])
        for r in range(N - 1):
            for s in range(v):
                for s2 in range(s):
                    clauses.append([-x(r, 0, s), -x(r + 1, 0, s2)])
    return clauses, nxt - 1, x


def solve(N: int, t: int, k: int, v: int, budget_s: float, solver_name: str = "cadical153",
          symmetry: bool = True) -> SatResult:
    from pysat.solvers import Solver

    clauses, n_vars, x = encode(N, t, k, v, symmetry)
    t0 = time.perf_counter()
    with Solver(name=solver_name, bootstrap_with=clauses) as s:
        timer = threading.Timer(budget_s, s.interrupt)
        timer.start()
        try:
            res = s.solve_limited(expect_interrupt=True)
        finally:
            timer.cancel()
        secs = time.perf_counter() - t0
        if res is None:
            return SatResult("UNKNOWN", None, secs, n_vars, len(clauses))
        if res is False:
            return SatResult("UNSAT", None, secs, n_vars, len(clauses))
        model = set(lit for lit in s.get_model() if lit > 0)
    a = np.zeros((N, k), dtype=np.int64)
    for r in range(N):
        for c in range(k):
            a[r, c] = next(sym for sym in range(v) if x(r, c, sym) in model)
    return SatResult("SAT", a, secs, n_vars, len(clauses))


def _child(conn, N, t, k, v, deadline, solver_name, symmetry):
    # Leave the solver's own interrupt a little before the hard kill so a clean UNKNOWN is usually reported.
    budget = max(0.0, deadline - time.time() - 2.0)
    r = solve(N, t, k, v, budget, solver_name, symmetry)
    conn.send((r.status, None if r.array is None else r.array.tolist(), r.seconds, r.n_vars, r.n_clauses))
    conn.close()


def solve_hard(N: int, t: int, k: int, v: int, deadline: float, solver_name: str = "cadical153",
               symmetry: bool = True) -> SatResult:
    """Like `solve`, but with a hard wall-clock stop: encoding and solving run in a child process, which is
    killed at `deadline` (a `time.time()` value) if it has not finished. A kill is reported as UNKNOWN with
    n_vars = n_clauses = -1. `seconds` is the parent's wall time, so it includes process start and encoding."""
    import multiprocessing as mp

    t0 = time.perf_counter()
    if deadline <= time.time():
        return SatResult("UNKNOWN", None, 0.0, -1, -1)
    parent, child = mp.Pipe(duplex=False)
    p = mp.Process(target=_child, args=(child, N, t, k, v, deadline, solver_name, symmetry), daemon=True)
    p.start()
    child.close()
    got = parent.poll(max(0.0, deadline - time.time()))
    if not got:
        p.kill()
        p.join()
        return SatResult("UNKNOWN", None, time.perf_counter() - t0, -1, -1)
    try:
        status, arr, _, n_vars, n_clauses = parent.recv()
    except EOFError:  # child died without reporting
        p.join()
        raise RuntimeError(f"SAT child exited with code {p.exitcode} and no result")
    p.join()
    a = None if arr is None else np.array(arr, dtype=np.int64)
    return SatResult(status, a, time.perf_counter() - t0, n_vars, n_clauses)

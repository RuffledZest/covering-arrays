"""SAT search over orbit-starter forms (Phase 5a). Encoding and its proof: docs/proofs/orbit-starter.md.

The unknowns are the starters' digits only; the cyclic symmetry is built in (one covering clause per orbit
of t-sets and per coset of symbol tuples), so the encoding is much smaller than a plain CA encoding.
A result is SAT (starters, to be built with ca.constructions.orbit_starter.build and checked by the
verifiers), UNSAT (no array of this form exists, under normalisation N2), or UNKNOWN (killed at the
deadline). Use `solve_form_hard` for budgets: the solver ignores its own interrupt (GIL).
"""

from __future__ import annotations

import time
from itertools import combinations, product

from ca.constructions.orbit_starter import Form


def orbit_reps(form: Form) -> list[tuple[int, ...]]:
    """One t-subset of columns (sorted) per orbit of Z_n."""
    seen: set[tuple[int, ...]] = set()
    reps = []
    for C in combinations(range(form.k), form.t):
        if C in seen:
            continue
        reps.append(C)
        for g in range(form.n):
            seen.add(tuple(sorted(form.act(g, c) for c in C)))
    return reps


def tuple_reps(form: Form) -> list[tuple[int, ...]]:
    """One tuple per coset of the diagonal H (H = Z_v: first entry 0), minus constants if form.const."""
    out = []
    for u in product(range(form.v), repeat=form.t):
        if form.develop and u[0] != 0:
            continue
        if form.const and len(set(u)) == 1:
            continue
        out.append(u)
    return out


def norm_column(form: Form) -> int:
    return form.o * form.n if form.f else 0


def iter_clauses(form: Form, extra_zero: tuple[int, ...] = ()):
    """Yield the clauses one by one (so large encodings need not be held as Python lists)."""
    s, k, v, n = form.s, form.k, form.v, form.n
    X = var_map(form)
    for i in range(s):
        for c in range(k):
            yield [X(i, c, a) for a in range(v)]
            for a in range(v):
                for b in range(a + 1, v):
                    yield [-X(i, c, a), -X(i, c, b)]
        if form.develop:  # normalisation N2
            yield [X(i, norm_column(form), 0)]
        for c in extra_zero:
            yield [X(i, c, 0)]
    nxt = s * k * v + 1
    H = range(v) if form.develop else range(1)
    for C in orbit_reps(form):
        cols = [[form.act(-g, c) for c in C] for g in range(n)]
        for u in tuple_reps(form):
            first = nxt
            for i in range(s):
                for g in range(n):
                    for h in H:
                        for c, uj in zip(cols[g], u):
                            yield [-nxt, X(i, c, (uj - h) % v)]
                        nxt += 1
            yield list(range(first, nxt))


def var_map(form: Form):
    k, v = form.k, form.v

    def X(i, c, a):
        return 1 + (i * k + c) * v + a

    return X


def encode(form: Form, extra_zero: tuple[int, ...] = ()):
    """Clauses as a list, the number of variables, and the variable map (for tests and small instances)."""
    clauses = list(iter_clauses(form, extra_zero))
    return clauses, encoding_size(form)[0], var_map(form)


def solve_form(form: Form, solver_name: str = "cadical153", extra_zero: tuple[int, ...] = (),
               count_limit: int = 1):
    """Returns (status, list of starters found, n_vars, n_clauses). With count_limit > 1, enumerates up to
    that many distinct solutions (projected on the starter variables) with blocking clauses."""
    from pysat.solvers import Solver

    X = var_map(form)
    n_vars, n_clauses = encoding_size(form)
    found = []
    with Solver(name=solver_name) as sv:
        for cl in iter_clauses(form, extra_zero):
            sv.add_clause(cl)
        while len(found) < count_limit:
            if not sv.solve():
                break
            model = set(l for l in sv.get_model() if l > 0)
            x = [[next(a for a in range(form.v) if X(i, c, a) in model) for c in range(form.k)]
                 for i in range(form.s)]
            found.append(x)
            sv.add_clause([-X(i, c, x[i][c]) for i in range(form.s) for c in range(form.k)])
    status = "SAT" if found else "UNSAT"
    return status, found, n_vars, n_clauses


def solve_form_hard(form: Form, deadline: float, **kw):
    """(status, starters, n_vars, n_clauses, seconds); status UNKNOWN when killed at the deadline."""
    from ca.search import hardstop

    st, val, secs = hardstop.run(_solve_kw, (form, kw), deadline)
    if st == "killed":
        return "UNKNOWN", [], -1, -1, secs
    if st == "error":
        raise RuntimeError(val)
    status, starters, n_vars, n_clauses = val
    return status, starters, n_vars, n_clauses, secs


def _solve_kw(form, kw):
    return solve_form(form, **kw)


def encoding_size(form: Form) -> tuple[int, int]:
    """(variables, clauses) without building the clause list."""
    s, k, v, n = form.s, form.k, form.v, form.n
    hsz = v if form.develop else 1
    reps, tups = len(orbit_reps(form)), len(tuple_reps(form))
    aux = reps * tups * s * n * hsz
    base = s * k * (1 + v * (v - 1) // 2) + (s if form.develop else 0)
    return s * k * v + aux, base + reps * tups + aux * form.t


if __name__ == "__main__":
    import sys

    f = Form(*map(int, sys.argv[1:4]))
    t0 = time.time()
    print(solve_form(f), time.time() - t0)

"""Orbit-starter forms (docs/proofs/orbit-starter.md): construction, encoding, and agreement with the C kernel."""

from __future__ import annotations

import time
from itertools import product

import numpy as np
import pytest

from ca.constructions.cyclic_starter import cyclic_starter_array
from ca.constructions.orbit_starter import Form, build
from ca.verify import verify

pytest.importorskip("pysat")

from ca.search.orbit_sat import encode, encoding_size, orbit_reps, solve_form, solve_form_hard  # noqa: E402


def rows(a):
    return sorted(map(tuple, np.asarray(a).tolist()))


@pytest.mark.parametrize("starter,variant", [("01120200221010", "A"), ("01210221211222201110", "B"),
                                             ("0112010211012210100000", "C")])
def test_build_matches_phase4_module(starter, variant):
    x = [int(c) for c in starter]
    F = Form(3, 3, len(x), f=1 if variant == "B" else 0, const=variant != "C")
    assert rows(build(F, [x + [0]] if variant == "B" else [x])) == rows(cyclic_starter_array(starter, 3, variant))


def test_shape_and_orbits():
    F = Form(3, 4, 5, o=2, f=1, s=2, const=True)
    a = build(F, np.zeros((2, F.k), dtype=int))
    assert a.shape == (F.N, F.k) == (2 * 5 * 4 + 4, 11)
    # every t-set lies in exactly one orbit, and orbits have size n or a divisor of n
    from math import comb
    reps = orbit_reps(F)
    total = 0
    for C in reps:
        orb = {tuple(sorted(F.act(g, c) for c in C)) for g in range(F.n)}
        assert F.n % len(orb) == 0
        total += len(orb)
    assert total == comb(F.k, 3)


def test_encoding_size_formula():
    for F in [Form(3, 3, 14, const=True), Form(3, 3, 7, o=2, s=2, f=1), Form(2, 3, 5, o=4, f=1, develop=False,
                                                                             const=True)]:
        cl, nv, _ = encode(F)
        assert (nv, len(cl)) == encoding_size(F)
        assert max(abs(l) for c in cl for l in c) == nv


def _theorem_condition(F, x):
    """(★) checked directly, for small cases (independent of the SAT encoding)."""
    H = range(F.v) if F.develop else range(1)
    for C in orbit_reps(F):
        for u in product(range(F.v), repeat=F.t):
            if F.const and len(set(u)) == 1:
                continue
            if not any(all((x[i][F.act(-g, c)] + h) % F.v == uj for c, uj in zip(C, u))
                       for i in range(F.s) for g in range(F.n) for h in H):
                return False
    return True


SMALL = [Form(2, 3, 4, o=2, f=1, const=True),             # k = 9, N = 15, one starter, fixed column
         Form(2, 3, 2, o=2, f=1, s=2, const=True),        # two starters, two orbits, fixed column
         Form(2, 3, 4, s=2, develop=False, const=True),   # H = {0}
         Form(3, 2, 3, f=1, s=2, develop=False, const=True),
         Form(3, 2, 2, o=2, f=1, s=2, const=True),        # t = 3, two starters, two orbits
         Form(3, 2, 5, s=2, const=False)]


@pytest.mark.parametrize("F", SMALL)
def test_theorem_and_encoding_match_brute_force(F):
    # every starter tuple: (★) on orbit representatives <=> the verifier on the whole array; and the SAT
    # enumeration finds exactly the valid starters (divided by v^s under normalisation N2)
    valid = 0
    for flat in product(range(F.v), repeat=F.s * F.k):
        x = [list(flat[i * F.k:(i + 1) * F.k]) for i in range(F.s)]
        c = _theorem_condition(F, x)
        assert c == verify(build(F, x), F.t, F.v).ok
        valid += c
    assert valid > 0
    _, found, _, _ = solve_form(F, count_limit=10 ** 6)
    assert len(found) == (valid // F.v ** F.s if F.develop else valid)
    assert all(verify(build(F, x), F.t, F.v).ok for x in found)


def _kernel():
    from ca.search import cyclic_kernel

    if cyclic_kernel.find() is None:
        pytest.skip("cyclic_starter kernel not built (python scripts/build_c.py)")
    return cyclic_kernel


@pytest.mark.parametrize("n,f,c", [(12, 0, True), (13, 0, True), (14, 0, True), (14, 0, False), (14, 1, True),
                                   (16, 0, True), (16, 1, True)])
def test_sat_counts_match_c_kernel(n, f, c):
    # same normalisation as the kernel: x_0 = 0 (and x_inf = 0 via N2 when f = 1, as in the kernel)
    kernel = _kernel()
    F = Form(3, 3, n, f=f, const=c)
    st, found, _, _ = solve_form(F, extra_zero=(0,) if f else (), count_limit=500)
    count, _ = kernel.run("B" if f else ("A" if c else "C"), n, 0)
    assert len(found) == count
    assert all(verify(build(F, x), 3, 3).ok for x in found)


@pytest.mark.parametrize("F,expected", [
    (Form(2, 3, 5, o=4, f=0, const=False), "UNSAT"),
    (Form(2, 3, 4, o=5, f=0, const=True), "UNSAT"),
    (Form(3, 3, 7, o=2, s=2, const=True), "SAT"),                    # Phase 5a T1: CA(45; 3, 14, 3)
    (Form(2, 3, 6, o=2, s=2, develop=False, const=True), "SAT"),     # Phase 5a T3: CA(15; 2, 12, 3)
    (Form(2, 3, 14, develop=False, const=False), "UNSAT"),           # Phase 5a T3: N = 14, k = 14
])
def test_sat_answers_are_verified(F, expected):
    # statuses pinned from the Phase 5a runs (and the Glucose 4 cross-check for the UNSAT ones)
    st, found, _, _ = solve_form(F)
    assert st == expected
    if st == "SAT":
        assert verify(build(F, found[0]), F.t, F.v).ok


def test_solve_form_hard_stops():
    F = Form(3, 3, 19, f=1, const=True)  # enumerating all 114 solutions takes minutes
    t0 = time.time()
    st, found, *_ , secs = solve_form_hard(F, time.time() + 3, count_limit=10_000)
    assert st == "UNKNOWN" and time.time() - t0 < 8


def test_runner_budgets_cover_every_target():
    import importlib.util
    from pathlib import Path

    from ca.search.orbit_targets import RERUNS, TARGETS

    path = Path(__file__).resolve().parent.parent / "scripts" / "run_orbit_targets.py"
    spec = importlib.util.spec_from_file_location("run_orbit_targets", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert set(mod.BUDGETS) == set(TARGETS) | set(RERUNS)
    assert sum(mod.BUDGETS[t][0] for t in TARGETS) == 190  # docs/phase-5a/plan.md total
    assert mod.BUDGETS["R1"] == (60, 120)  # docs/phase-5b/plan.md


def test_rerun_r1_is_exactly_the_not_run_forms_smallest_first():
    import csv
    from pathlib import Path

    from ca.search.orbit_targets import instances

    runs = Path(__file__).resolve().parent.parent / "docs" / "phase-5a" / "runs.csv"
    with open(runs, encoding="utf-8") as fh:
        want = {(r["target"], r["form"]) for r in csv.DictReader(fh)
                if r["target"] in ("T1", "T1b") and r["result"].startswith("not run")}
    rows = instances("R1")
    assert len(rows) == len(want) == 207
    assert {r[0].label() for r in rows} == {f for _, f in want}
    sizes = [r[3] for r in rows]
    assert sizes == sorted(sizes)

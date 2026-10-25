"""The SAT encoding must find arrays that exist and refute sizes known to be impossible."""

from __future__ import annotations

import pytest

pytest.importorskip("pysat")

import time  # noqa: E402

from ca.search.sat_ca import solve_hard  # noqa: E402


def solve(N, t, k, v, budget_s, symmetry=True):
    # solve()'s own budget is not enforced by cadical153 (see ca/search/sat_ca.py); use the hard stop so a
    # regression fails the test instead of hanging it
    return solve_hard(N, t, k, v, deadline=time.time() + budget_s, symmetry=symmetry)
from ca.verify import verify  # noqa: E402


@pytest.mark.parametrize("N,t,k,v", [(5, 2, 4, 2), (9, 2, 4, 3), (11, 2, 5, 3), (12, 3, 5, 2)])
def test_finds_known_arrays(N, t, k, v):
    r = solve(N, t, k, v, budget_s=60)
    assert r.status == "SAT"
    assert verify(r.array, t, v).ok


@pytest.mark.parametrize("N,t,k,v", [(4, 2, 4, 2), (8, 2, 4, 3), (10, 2, 5, 3), (7, 3, 4, 2)])
def test_refutes_impossible_sizes(N, t, k, v):
    # Known exact values: CAN(2,4,2) = 5, CAN(2,4,3) = 9, CAN(2,5,3) = 11; and 7 < 2^3 rows can never
    # be strength 3 over 2 symbols.
    r = solve(N, t, k, v, budget_s=60)
    assert r.status == "UNSAT"


def test_symmetry_breaking_keeps_solutions():
    with_sym = solve(9, 2, 4, 3, budget_s=60, symmetry=True)
    without = solve(9, 2, 4, 3, budget_s=60, symmetry=False)
    assert with_sym.status == without.status == "SAT"


def test_hard_stop_kills_on_time():
    import time

    from ca.search.sat_ca import solve_hard

    # CA(14; 2, 11, 3) is far beyond 3 seconds; the child must be killed at the deadline, not after.
    t0 = time.time()
    r = solve_hard(14, 2, 11, 3, deadline=t0 + 3)
    assert r.status == "UNKNOWN"
    assert time.time() - t0 < 6


def test_hard_stop_returns_results():
    import time

    from ca.search.sat_ca import solve_hard

    r = solve_hard(9, 2, 4, 3, deadline=time.time() + 60)
    assert r.status == "SAT" and verify(r.array, 2, 3).ok
    assert solve_hard(8, 2, 4, 3, deadline=time.time() + 60).status == "UNSAT"


def test_runner_groups_and_compiles():
    import importlib.util
    from pathlib import Path

    path = Path(__file__).resolve().parent.parent / "scripts" / "run_sat_targets.py"
    spec = importlib.util.spec_from_file_location("run_sat_targets", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.runs_for(["B", "C2"]) == [("B", ["B1", "B2"]), ("C", ["C2"])]
    # each group's total budget equals the sum of its runs' budgets in the plan
    for g, total in mod.GROUPS.items():
        assert total == sum(b[4] for r, b in mod.TARGETS.items() if r[0] == g)


def test_orphaned_child_exits_by_itself():
    # Simulates the runner being killed: start the child directly and never kill it. The watchdog must end it
    # within the grace period after the deadline, even though the instance is far from solved.
    import multiprocessing as mp
    import time

    from ca.search import sat_ca

    parent, child = mp.Pipe(duplex=False)
    deadline = time.time() + 2
    p = mp.Process(target=sat_ca._child, args=(child, 14, 2, 11, 3, deadline, "cadical153", True))
    p.start()
    p.join(timeout=2 + sat_ca.WATCHDOG_GRACE_S + 10)
    alive = p.is_alive()
    if alive:
        p.kill()
    assert not alive
    assert time.time() - deadline < sat_ca.WATCHDOG_GRACE_S + 10
    # it was killed (TerminateProcess code 9 on Windows, SIGKILL on POSIX), not finished with a result
    assert p.exitcode in (9, -9)
    assert not parent.poll(0)

"""The SAT encoding must find arrays that exist and refute sizes known to be impossible."""

from __future__ import annotations

import pytest

pytest.importorskip("pysat")

from ca.search.sat_ca import solve  # noqa: E402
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

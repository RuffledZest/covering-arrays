"""The difference condition in docs/proofs/cyclic-starter.md must agree with the verifier on every starter."""

from __future__ import annotations

from itertools import product

import numpy as np
import pytest

from ca.constructions.cyclic_starter import cyclic_starter_array
from ca.verify import verify


def condition(x: list[int], v: int, variant: str) -> bool:
    n = len(x)
    full = {(d1, d2) for d1 in range(v) for d2 in range(v)}
    need = full if variant == "C" else full - {(0, 0)}
    for a in range(1, n):
        for b in range(a + 1, n):
            if not need <= {((x[(j + a) % n] - x[j]) % v, (x[(j + b) % n] - x[j]) % v) for j in range(n)}:
                return False
    if variant == "B":
        for a in range(1, n):
            if not need <= {((x[(j + a) % n] - x[j]) % v, x[j]) for j in range(n)}:
                return False
    return True


@pytest.mark.parametrize("variant", ["A", "B", "C"])
@pytest.mark.parametrize("n,v", [(5, 2), (6, 2), (7, 2), (5, 3), (6, 3)])
def test_condition_matches_verifier_exhaustively(n, v, variant):
    positives = 0
    for x in product(range(v), repeat=n):
        ok = condition(list(x), v, variant)
        assert ok == verify(cyclic_starter_array(list(x), v, variant), 3, v).ok, x
        positives += ok
    # v = 2 has valid starters at these n (so both directions are tested); v = 3 has none below n = 14
    assert (positives > 0) == (v == 2)


KNOWN_V3 = [("01120200221010", "A"), ("0121101110200100", "A"), ("01210221211222201110", "B"),
            ("0112010211012210100000", "C")]


@pytest.mark.parametrize("starter,variant", KNOWN_V3)
def test_known_v3_starters_and_mutations(starter, variant):
    x = [int(c) for c in starter]
    assert condition(x, 3, variant) and verify(cyclic_starter_array(x, 3, variant), 3, 3).ok
    for j in range(len(x)):  # every single-symbol change: condition and verifier still agree
        y = x.copy()
        y[j] = (y[j] + 1) % 3
        assert condition(y, 3, variant) == verify(cyclic_starter_array(y, 3, variant), 3, 3).ok


@pytest.mark.parametrize("n", [7, 8, 9])
def test_condition_matches_verifier_random_v3(n):
    rng = np.random.default_rng(20261025 + n)
    for _ in range(200):
        x = rng.integers(0, 3, n).tolist()
        for variant in "ABC":
            assert condition(x, 3, variant) == verify(cyclic_starter_array(x, 3, variant), 3, 3).ok


def test_saved_candidate_satisfies_condition():
    assert condition([int(c) for c in "01210221211222201110"], 3, "B")
    assert not condition([int(c) for c in "01210221211222201110"], 3, "C")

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


def _count_all(n: int, variant: str) -> tuple[int, str | None]:
    """Count starters with x_0 = 0 satisfying `condition`, vectorised; also the first in the kernel's order
    (x_1 is the least significant base-3 digit of the enumeration index)."""
    idx = np.arange(3 ** (n - 1), dtype=np.int64)
    X = np.zeros((idx.size, n), dtype=np.int8)
    r = idx.copy()
    for i in range(1, n):
        X[:, i] = r % 3
        r //= 3
    full = 0x1FF if variant == "C" else 0x1FE
    keep = np.arange(idx.size)

    def ok(d1, d2):
        codes = (3 * d1 + d2).astype(np.int64)
        return (np.bitwise_or.reduce(np.left_shift(1, codes), axis=1) & full) == full

    if variant == "B":
        for a in range(1, n):
            Y = X[keep]
            keep = keep[ok((np.roll(Y, -a, axis=1) - Y) % 3, (-Y) % 3)]
    for a in range(1, n):
        for b in range(a + 1, n):
            Y = X[keep]
            keep = keep[ok((np.roll(Y, -a, axis=1) - Y) % 3, (np.roll(Y, -b, axis=1) - Y) % 3)]
    first = "".join(map(str, X[keep[0]])) if keep.size else None
    return int(keep.size), first


@pytest.mark.parametrize("variant", ["A", "B", "C"])
@pytest.mark.parametrize("n", [12, 13, 14, 16])
def test_c_kernel_matches_python(n, variant):
    from ca.search import cyclic_kernel

    if cyclic_kernel.find() is None:
        pytest.skip("cyclic_starter kernel not built (python scripts/build_c.py)")
    count, starters = cyclic_kernel.run(variant, n, 1000)
    py_count, py_first = _count_all(n, variant)
    assert count == py_count
    assert (starters[0] if starters else None) == py_first
    for s in starters:
        x = [int(c) for c in s]
        assert condition(x, 3, variant) and verify(cyclic_starter_array(x, 3, variant), 3, 3).ok
    if (n, variant) in {(14, "A"), (16, "A")}:  # the runs.csv counts behind the saved reproductions
        assert count == {14: 28, 16: 64}[n]

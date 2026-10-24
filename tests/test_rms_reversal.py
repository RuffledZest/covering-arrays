"""Direct check of Lemma C in docs/proofs/rms-column-reversal.md, independent of any CA verifier:
for x, y distinct points of PG(2, q) (as alpha^j, 0 <= j < w) and a, b in GF(q)*, the inverses of
x, y and z = a x + b y are linearly independent over GF(q)."""

from __future__ import annotations

import numpy as np
import pytest

from ca.constructions.cphf import det_batch
from ca.gf import GF, extension


def coords(E, x: int, q: int) -> list[int]:
    return [(x // q**i) % q for i in range(3)]


@pytest.mark.parametrize("q", [2, 3, 4, 5, 7])
def test_inversion_breaks_every_collinear_triple(q):
    E, F = extension(q, 3), GF(q)
    alpha, w = E.primitive, q * q + q + 1
    pts = [E.power(alpha, j) for j in range(w)]
    mats = []
    for i in range(w):
        for j in range(i + 1, w):
            x, y = pts[i], pts[j]
            for a in range(1, q):
                for b in range(1, q):
                    z = int(E.add[E.mul[a, x], E.mul[b, y]])
                    assert z != 0
                    mats.append([coords(E, int(E.inv[u]), q) for u in (x, y, z)])
    dets = det_batch(F, np.array(mats, dtype=np.int64))
    assert (dets != 0).all()


@pytest.mark.parametrize("q", [3, 4, 5])
def test_points_alpha_j_are_distinct(q):
    E = extension(q, 3)
    alpha, w = E.primitive, q * q + q + 1
    pts = [E.power(alpha, j) for j in range(w)]
    for i in range(w):
        for lam in range(1, q):
            for j in range(i + 1, w):
                assert int(E.mul[lam, pts[i]]) != pts[j]


@pytest.mark.parametrize("q", [3, 4, 5])
def test_second_block_works_for_any_multiplier(q):
    """Remark in the proof: gamma'_j = lam * alpha^{-j} works for every lam in K*, not only RMS's
    lam = alpha^{w-1}. Checked as a 2-row CPHF with the independent determinant test."""
    from ca.constructions.cphf import uncovered_sets

    E = extension(q, 3)
    alpha, w = E.primitive, q * q + q + 1

    def tr(x):
        return int(E.add[E.add[x, E.power(x, q)], E.power(x, q * q)])

    def row(gammas):
        return [[tr(int(E.mul[e, g])) for e in (1, q, q * q)] for g in gammas]

    first = row([E.power(alpha, j) for j in range(w)])
    rng = np.random.default_rng(q)
    for lam in rng.choice(np.arange(1, E.order), size=5, replace=False):
        second = row([int(E.mul[int(lam), E.inv[E.power(alpha, j)]]) for j in range(w)])
        assert uncovered_sets(np.array([first, second]), q) == []
    # squaring (alpha^{2j}) also works for odd q but not in characteristic 2, where
    # (x + y)^2 = x^2 + y^2 keeps collinear triples collinear (remark 2 in the proof)
    second = row([E.power(alpha, 2 * j) for j in range(w)])
    assert (uncovered_sets(np.array([first, second]), q) == []) == (q % 2 == 1)

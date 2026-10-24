"""Covering perfect hash families (CPHFs) and their expansion into covering arrays.

Sherwood, Martirosyan, Colbourn (2006), Covering arrays of higher strength from permutation vectors,
J. Combin. Des. 14, 202-213; Wagner, Colbourn, Simos (2022), IPO strategies for covering perfect
hash families (CPHF form); Groemping (2026) Secs. 3.4, 3.7, 6.6.

A CPHF(n; k, q, t) here is an n x k array whose entries are vectors in GF(q)^t. Row r expands to the
q^t x k block  B_r[x, j] = <x, h_{r,j}>  for x in GF(q)^t. A set of t columns is covered by row r
iff the t x t matrix [h_{r,j1}; ...; h_{r,jt}] is nonsingular over GF(q) (then x -> (<x,h_j>)_j is
a bijection onto GF(q)^t). The CPHF condition: every t-set of columns is covered by some row.

Expansion:
    CPHF form  (``sherwood=False``): every block has the zero row x = 0; keep it once.
                N = n (q^t - 1) + 1.
    SCPHF form (``sherwood=True``): every vector has first coordinate 1, so the q rows with
                x = (c, 0, ..., 0) are constant (c, ..., c) in every block; keep them once.
                N = n (q^t - q) + q.
"""

from __future__ import annotations

from itertools import combinations, permutations, product

import numpy as np

from ca.gf import GF, Field


def _perm_sign(p: tuple[int, ...]) -> int:
    sign, seen = 1, list(p)
    for i in range(len(seen)):
        while seen[i] != i:
            j = seen[i]
            seen[i], seen[j] = seen[j], seen[i]
            sign = -sign
    return sign


def det_batch(F: Field, mats: np.ndarray) -> np.ndarray:
    """Determinants over F of a batch of t x t matrices (shape (..., t, t)), by the Leibniz formula
    with table lookups (t <= 5 keeps t! small)."""
    t = mats.shape[-1]
    total = np.zeros(mats.shape[:-2], dtype=np.int64)
    for p in permutations(range(t)):
        term = mats[..., 0, p[0]]
        for i in range(1, t):
            term = F.mul[term, mats[..., i, p[i]]]
        total = F.add[total, term if _perm_sign(p) == 1 else F.neg[term]]
    return total


def uncovered_sets(H: np.ndarray, q: int) -> list[tuple[int, ...]]:
    """t-sets of columns covered by no row of H (shape n x k x t). Empty list = valid CPHF."""
    F = GF(q)
    n, k, t = H.shape
    sets = np.array(list(combinations(range(k), t)), dtype=np.int64)
    covered = np.zeros(len(sets), dtype=bool)
    for r in range(n):
        dets = det_batch(F, H[r][sets])  # (#sets, t, t)
        covered |= dets != 0
    return [tuple(map(int, s)) for s in sets[~covered]]


def expand(H: np.ndarray, q: int, *, sherwood: bool = False) -> np.ndarray:
    """Covering array from a (S)CPHF given as an n x k x t integer array of GF(q) elements."""
    F = GF(q)
    H = np.asarray(H, dtype=np.int64)
    n, k, t = H.shape
    if sherwood and not (H[:, :, 0] == 1).all():
        raise ValueError("SCPHF vectors must have first coordinate 1")
    xs = np.array(list(product(range(q), repeat=t)), dtype=np.int64)[:, ::-1]  # x_0 fastest
    if sherwood:
        shared = (xs[:, 1:] == 0).all(axis=1)
    else:
        shared = (xs == 0).all(axis=1)
    blocks = []
    for r in range(n):
        block = np.zeros((len(xs), k), dtype=np.int64)
        for i in range(t):
            block = F.add[block, F.mul[xs[:, i:i + 1], H[r][None, :, i]]]
        blocks.append(block[~shared])
    blocks.append(np.zeros((int(shared.sum()), k), dtype=np.int64) if not sherwood else
                  np.repeat(np.arange(q)[:, None], k, axis=1))
    return np.vstack(blocks)


def bush_cphf(q: int, t: int) -> np.ndarray:
    """The Bush OA as a 1-row CPHF: vectors (1, x, ..., x^{t-1}) and (0, ..., 0, 1)."""
    from ca.constructions.bush import bush_columns

    return np.array([bush_columns(q, t)], dtype=np.int64)


def rms_cphf(q: int) -> np.ndarray:
    """RMS as a 2-row CPHF over GF(q), t = 3. Writing beta = sum_m c_m e_m in the basis
    e_m = x^m of GF(q^3) over GF(q), Tr(beta alpha^j) = sum_m c_m Tr(e_m alpha^j), so column j of
    row 1 is the vector (Tr(e_m alpha^j))_m and row 2 is the same with columns reversed."""
    from ca.gf import extension

    E = extension(q, 3)
    alpha, w = E.primitive, q * q + q + 1

    def tr(x: int) -> int:
        return int(E.add[E.add[x, E.power(x, q)], E.power(x, q * q)])

    basis = [1, q, q * q]  # x^0, x^1, x^2 as elements of the extension
    row = []
    for j in range(w):
        aj = E.power(alpha, j)
        row.append([tr(int(E.mul[e, aj])) for e in basis])
    row = np.array(row, dtype=np.int64)
    return np.stack([row, row[::-1]])

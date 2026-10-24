"""Bush (1952) orthogonal arrays from polynomials over GF(q).

K. A. Bush, Orthogonal arrays of index unity, Ann. Math. Statist. 23 (1952) 426-434.
See also Hedayat, Sloane, Stufken (1999), Thm 3.1; Groemping (2026) Sec. 3.2 and 3.4.2.

OA(q^t; t, q+1, q) for a prime power q and 2 <= t <= q. Rows are the q^t polynomials
f(x) = a_0 + a_1 x + ... + a_{t-1} x^{t-1} over GF(q); column x in GF(q) holds f(x), and the column
"at infinity" holds the leading coefficient a_{t-1}. Any t columns form a t x t Vandermonde-type
system with a unique solution, so every t-tuple appears exactly once.

For t = 3 and q even there is one more column, holding a_1: the points (1, x, x^2), (0, 0, 1) and
(0, 1, 0) form a hyperoval in PG(2, q), so any three of the q + 2 coefficient vectors are linearly
independent. This gives OA(q^3; 3, q+2, q) (Bush 1952; Groemping 2026 Sec. 3.4.2).
"""

from __future__ import annotations

from itertools import product

import numpy as np

from ca.gf import GF


def bush_columns(q: int, t: int) -> list[tuple[int, ...]]:
    """Coefficient vectors h (length t) such that column h of the OA holds sum_i a_i h_i."""
    if not 2 <= t <= q:
        raise ValueError(f"Bush construction needs 2 <= t <= q (got t={t}, q={q})")
    F = GF(q)
    cols = [tuple(F.power(x, i) if (x or i == 0) else 0 for i in range(t)) for x in range(q)]
    cols.append(tuple([0] * (t - 1) + [1]))  # point at infinity: a_{t-1}
    if t == 3 and q % 2 == 0:
        cols.append((0, 1, 0))  # hyperoval nucleus: a_1
    return cols


def bush_oa(q: int, t: int) -> np.ndarray:
    """OA(q^t; t, k, q) with k = q+1 (or q+2 when t = 3 and q is even); rows in lexicographic
    order of (a_0, ..., a_{t-1})."""
    F = GF(q)
    H = np.array(bush_columns(q, t), dtype=np.int64)  # k x t
    rows = np.array(list(product(range(q), repeat=t)), dtype=np.int64)  # q^t x t
    out = np.zeros((rows.shape[0], H.shape[0]), dtype=np.int64)
    for i in range(t):
        out = F.add[out, F.mul[rows[:, i:i + 1], H[None, :, i]]]
    return out

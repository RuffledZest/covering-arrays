"""Raaphorst-Moura-Stevens: CA(2q^3 - 1; 3, q^2 + q + 1, q) from an LFSR (m-)sequence.

S. Raaphorst, L. Moura, B. Stevens, A construction for strength-3 covering arrays from linear
feedback shift register sequences, Des. Codes Cryptogr. 73 (2014) 949-968, Thm 2 and main
construction. Restated in Tzanakis, Moura, Panario, Stevens (manuscript, uottawa), Sec. 2:

    Let alpha be a primitive element of GF(q^3), w = q^2 + q + 1, a_i = Tr(alpha^i) with
    Tr(x) = x + x^q + x^{q^2}. M(alpha) has rows i = 0..q^3-2 and columns j = 0..w-1 with entry
    a_{i+j} = Tr(alpha^{i+j}). M'(alpha) is M(alpha) with its columns in reverse order.
    Stacking M, M' and one all-zero row gives a CA(2q^3 - 1; 3, w, q).

Coverage (RMS Thm 2): columns j1, j2, j3 are covered by M iff alpha^j1, alpha^j2, alpha^j3 are
linearly independent over GF(q), i.e. the corresponding points of PG(2, q) are not collinear.
Reversing the columns maps every collinear triple to a non-collinear one (the part of the proof we
take from the paper; checked here by the verifiers for each q built).
"""

from __future__ import annotations

import numpy as np

from ca.gf import extension


def trace_sequence(q: int) -> tuple[np.ndarray, int]:
    """(Tr(alpha^i) for i = 0..q^3-2, alpha) in GF(q^3) built over GF(q)."""
    E = extension(q, 3)
    alpha = E.primitive
    seq = np.empty(q**3 - 1, dtype=np.int64)
    x = 1
    for i in range(q**3 - 1):
        tr = E.add[E.add[x, E.power(x, q)], E.power(x, q * q)]
        if tr >= q:
            raise AssertionError("trace left the base field")  # cannot happen in a correct field
        seq[i] = tr
        x = int(E.mul[x, alpha])
    return seq, alpha


def rms_array(q: int) -> np.ndarray:
    seq, _ = trace_sequence(q)
    n, w = q**3 - 1, q * q + q + 1
    idx = (np.arange(n)[:, None] + np.arange(w)[None, :]) % n
    m = seq[idx]
    return np.vstack([m, m[:, ::-1], np.zeros((1, w), dtype=np.int64)])

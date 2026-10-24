"""Cyclotomic covering arrays (prime q only).

C. J. Colbourn, Covering arrays from cyclotomy, Des. Codes Cryptogr. 55 (2010) 201-219,
Constructions 4.1-4.4. Described in Groemping (2026) Sec. 6.1, which this follows.

For a prime q = 1 (mod v) with primitive root w, the cyclotomic vector is x_0 = 0 and
x_j = log_w(j) mod v for j != 0. The q x q matrix A has A[i, j] = x_{(j - i) mod q}.

    type 1   A                                         N = q,              k = q
    type 2   A plus constant rows 1..v-1                N = q + v - 1,      k = q
    type 3   A developed mod v (A, A+1, ..., A+v-1)     N = v q,            k = q
    type 3a  [A | 0] developed mod v                    N = v q,            k = q + 1
    type 4   [A ; 0-row] developed mod v                N = v q + v,        k = q
    type 4a  [A | 0 ; 0-row] developed mod v            N = v q + v,        k = q + 1

Which (q, type) reach which strength is **not** a theorem here: Colbourn (2010) established it by
computer checks for each q, and Groemping reports mistakes in the paper's tables. Every array we
build is checked by the verifiers; no general strength claim is made. A different primitive root
multiplies every x_j by a unit mod v, i.e. relabels symbols the same way in every column, so the
choice does not matter.
"""

from __future__ import annotations

import numpy as np


def _is_prime(n: int) -> bool:
    return n > 1 and all(n % d for d in range(2, int(n**0.5) + 1))


def primitive_root(q: int) -> int:
    phi = q - 1
    factors = {p for p in range(2, phi + 1) if phi % p == 0 and _is_prime(p)}
    return next(g for g in range(2, q) if all(pow(g, phi // p, q) != 1 for p in factors))


def cyclotomic_vector(q: int, v: int) -> np.ndarray:
    if not _is_prime(q):
        raise ValueError("only prime q is implemented")
    if (q - 1) % v:
        raise ValueError(f"need q = 1 (mod v); got q={q}, v={v}")
    g = primitive_root(q)
    x = np.zeros(q, dtype=np.int64)
    e, val = 0, 1
    for e in range(q - 1):
        x[val] = e % v
        val = val * g % q
    return x


def cyclotomy_matrix(q: int, v: int) -> np.ndarray:
    x = cyclotomic_vector(q, v)
    i, j = np.meshgrid(np.arange(q), np.arange(q), indexing="ij")
    return x[(j - i) % q]


def develop(a: np.ndarray, v: int) -> np.ndarray:
    return np.vstack([(a + s) % v for s in range(v)])


def cyclotomy_ca(q: int, v: int, ctype: str) -> np.ndarray:
    A = cyclotomy_matrix(q, v)
    zcol = np.zeros((q, 1), dtype=np.int64)
    if ctype == "1":
        return A
    if ctype == "2":
        return np.vstack([A, np.repeat(np.arange(1, v)[:, None], q, axis=1)])
    if ctype == "3":
        return develop(A, v)
    if ctype == "3a":
        return develop(np.hstack([A, zcol]), v)
    if ctype == "4":
        return develop(np.vstack([A, np.zeros((1, q), dtype=np.int64)]), v)
    if ctype == "4a":
        return develop(np.vstack([np.hstack([A, zcol]), np.zeros((1, q + 1), dtype=np.int64)]), v)
    raise ValueError(f"unknown type {ctype!r}")

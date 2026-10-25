"""One-starter cyclic strength-3 arrays over Z_v (Phase 4).

Variant "A": columns Z_n. Rows: the starter x shifted cyclically (column c of row (i, s) is x[c - i] + s
mod v) for every i in Z_n and s in Z_v, plus the v constant rows. N = v n + v, k = n.
Variant "B": columns Z_n plus a fixed column inf holding x_inf + s with x_inf = 0. N = v n + v, k = n + 1.
Variant "C": as "A" without the constant rows. N = v n, k = n.

The exact strength-3 condition (any v) is proved in docs/proofs/cyclic-starter.md. For v = 3 it is searched
exhaustively by ca/search/cyclic_starter.c. This module only builds the array from a starter; the CA verifiers decide.

The sizes N = 3k + 3 at k = 14 and 16 equal the table's "Cover starter (Colbourn, Torres-Jimenez)" entries,
which Groemping (2026, Sec. 6.3.5) reports as not located. Whether this is the same construction is not
known; only the sizes agree.
"""

from __future__ import annotations

import numpy as np


def cyclic_starter_array(starter: str | list[int], v: int = 3, variant: str = "A") -> np.ndarray:
    x = np.array([int(c) for c in starter], dtype=np.int64)
    n = len(x)
    if variant not in ("A", "B", "C"):
        raise ValueError("variant must be 'A', 'B' or 'C'")
    i = np.arange(n)[:, None]
    c = np.arange(n)[None, :]
    shifts = x[(c - i) % n]  # n x n
    if variant == "B":
        shifts = np.hstack([shifts, np.zeros((n, 1), dtype=np.int64)])
    k = shifts.shape[1]
    developed = np.vstack([(shifts + s) % v for s in range(v)])
    if variant == "C":  # no constant rows: N = v n
        return developed
    constants = np.repeat(np.arange(v)[:, None], k, axis=1)
    return np.vstack([developed, constants])

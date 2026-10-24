"""Chateauneuf-Kreher doubling: CA(N; 3, k, v) + CA(M; 2, k, v) -> CA(N + (v-1)M; 3, 2k, v).

M. Chateauneuf, D. L. Kreher, On the state of strength-three covering arrays, J. Combin. Des. 10
(2002) 217-238, Thm 4.1 (v = 2) and Thm 4.5 (general v); a Roux-type construction. Described in
Groemping (2026) Sec. 7.8.1 and CMTW (2006) Thm 3.2.

    [ D3   D3     ]      columns (f, 0) and (f, 1) for f = 0..k-1
    [ D2   D2 + 1 ]
    [ ...         ]      one block per shift s = 1..v-1, entries mod v
    [ D2   D2 + s ]

Triples of columns with three distinct f are covered by the top block. A triple {(f,0), (f,1), (g,h)}
needs (a, a+s, b): s = 0 comes from the top block (equal copies), s != 0 from block s, because D2
covers the pair (a, b) on columns f, g (or (a, b - s) when h = 1).
"""

from __future__ import annotations

import numpy as np


def ck_double(d3: np.ndarray, d2: np.ndarray, v: int) -> np.ndarray:
    d3 = np.asarray(d3, dtype=np.int64)
    d2 = np.asarray(d2, dtype=np.int64)
    if d3.shape[1] != d2.shape[1]:
        raise ValueError("ingredients must have the same number of columns")
    if (d3 < 0).any() or (d2 < 0).any():
        raise ValueError("fill don't-cares before doubling")
    top = np.hstack([d3, d3])
    blocks = [np.hstack([d2, (d2 + s) % v]) for s in range(1, v)]
    return np.vstack([top, *blocks])

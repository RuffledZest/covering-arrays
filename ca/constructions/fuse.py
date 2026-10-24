"""Symbol fusion: CA(N; t, k, v) -> CA(N - 2; t, k, v - 1).

Colbourn, Keri, Rivas Soriano, Schlage-Puchta (2010), Lemma 3.1 (proof); described in
Groemping (2026) Sec. 5.1. Steps:

1. In every column, swap symbols so that row 0 shows the top symbol v-1; drop row 0.
2. Call the new first row R. In each column c:
   - if R[c] == v-1, every other v-1 in column c becomes a don't-care;
   - otherwise every other v-1 in column c becomes R[c].
   Drop R.

Why it works for any t >= 2: take t columns C and a tuple T over {0..v-2}. A row other than the two
dropped ones that showed T on C still shows T. If T was shown only by R, pick a column c in C with
R[c] != v-1 (all of them, since T has no v-1) and look at the pattern equal to T except v-1 in one
column of C. Some row shows it in the original array; it is not row 0 (that row is all v-1, and
t >= 2 leaves a non-top entry) and not R (R has T there), so after step 2 it shows T. Full proof in
docs/reading-notes/fuse.md.
"""

from __future__ import annotations

import numpy as np

WILD = -1


def fuse(a: np.ndarray, v: int) -> np.ndarray:
    """One fusion step. Input symbols 0..v-1 (no don't-cares); output symbols 0..v-2 plus WILD."""
    a = np.array(a, dtype=np.int64)
    if (a < 0).any() or (a >= v).any():
        raise ValueError("fuse expects a full array over 0..v-1")
    if a.shape[0] < 2 or v < 3:
        raise ValueError("need at least 2 rows and v >= 3")
    top = v - 1
    for c in range(a.shape[1]):
        s = a[0, c]
        if s != top:
            col = a[:, c].copy()
            a[col == s, c] = top
            a[col == top, c] = s
    a = a[1:]
    r = a[0].copy()
    a = a[1:]
    for c in range(a.shape[1]):
        hit = a[:, c] == top
        a[hit, c] = WILD if r[c] == top else r[c]
    return a


def fill_dont_cares(a: np.ndarray, value: int = 0) -> np.ndarray:
    """Replace don't-cares with a fixed symbol (fusing again needs a full array)."""
    a = np.array(a, dtype=np.int64)
    a[a == WILD] = value
    return a


def fuse_times(a: np.ndarray, v: int, times: int) -> np.ndarray:
    """Fuse repeatedly: v -> v - times symbols, N -> N - 2*times rows. Don't-cares left by one step
    are filled with 0 before the next (any filling keeps coverage: promise rule)."""
    for i in range(times):
        a = fuse(fill_dont_cares(a) if i else a, v - i)
    return a

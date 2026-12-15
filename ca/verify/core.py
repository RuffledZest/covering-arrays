"""Covering-array verification.

A CA(N; t, k, v) is an N x k array over {0, ..., v-1} in which every choice of t columns shows
all v^t tuples. Two independent checkers live here:

- ``verify_reference``: plain Python with sets, written to be obviously correct.
- ``verify``: numpy, batches many column sets per pass; this is the one to use day to day.

Don't-care entries (``WILD``) follow the "promise" rule of ca-tools / caverify 0.2.0: a row
contributes nothing to a column set in which it has a don't-care, so a verified array stays
covering however the don't-cares are later filled.

This module must not import anything from the rest of ``ca`` (see docs/METHOD.md, working rules).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import combinations, product
from math import comb
from pathlib import Path

import numpy as np

WILD = -1
WILD_TOKENS = frozenset({"*", "-", "x", "na", "-1"})
MAX_EXAMPLES = 10


class ArrayFormatError(ValueError):
    """The input is not a well-formed array over {0, ..., v-1}."""


@dataclass
class Result:
    t: int
    v: int
    n: int
    k: int
    column_sets: int
    gap_sets: int = 0
    missing_tuples: int = 0
    examples: list[tuple[tuple[int, ...], tuple[int, ...]]] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return self.gap_sets == 0

    def summary(self) -> str:
        if self.ok:
            return (
                f"VERIFIED: CA(N={self.n}; t={self.t}, k={self.k}, v={self.v}) - "
                f"all {self.column_sets} column sets cover all {self.v ** self.t} tuples"
            )
        lines = [
            f"NOT A COVERING ARRAY: {self.gap_sets} of {self.column_sets} column sets have gaps "
            f"({self.missing_tuples} missing tuples total)"
        ]
        lines += [f"  missing: columns {c} tuple {tup}" for c, tup in self.examples]
        return "\n".join(lines)


def parse_array(text: str) -> np.ndarray:
    """Parse one row per line, entries separated by whitespace or commas.

    Symbols are taken as written: there is no 1-based auto-shift (unlike ca-tools), so an
    out-of-range symbol is reported rather than silently reinterpreted.
    """
    rows: list[list[int]] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        tokens = line.replace(",", " ").split()
        if not tokens:
            continue
        row = []
        for tok in tokens:
            if tok.lower() in WILD_TOKENS:
                row.append(WILD)
                continue
            try:
                row.append(int(tok))
            except ValueError:
                raise ArrayFormatError(f"line {lineno}: bad entry {tok!r}") from None
        if rows and len(row) != len(rows[0]):
            raise ArrayFormatError(
                f"line {lineno}: ragged row ({len(row)} entries, expected {len(rows[0])})"
            )
        rows.append(row)
    if not rows:
        raise ArrayFormatError("empty array")
    return np.array(rows, dtype=np.int64)


def read_array(path: str | Path) -> np.ndarray:
    return parse_array(Path(path).read_text(encoding="utf-8"))


def _check_params(a: np.ndarray, t: int, v: int) -> None:
    if a.ndim != 2 or a.shape[0] == 0:
        raise ArrayFormatError("array must be a non-empty 2-D matrix")
    if t < 1:
        raise ArrayFormatError(f"strength t={t} must be at least 1")
    if v < 2:
        raise ArrayFormatError(f"v={v} must be at least 2")
    if a.shape[1] < t:
        raise ArrayFormatError(f"{a.shape[1]} columns is fewer than t={t}")
    bad = (a != WILD) & ((a < 0) | (a >= v))
    if bad.any():
        r, c = map(int, np.argwhere(bad)[0])
        raise ArrayFormatError(f"symbol {int(a[r, c])} at row {r}, column {c} is outside 0..{v - 1}")


def verify_reference(a, t: int, v: int) -> Result:
    """Slow, plain checker: for each column set, collect the tuples seen into a set."""
    a = np.asarray(a, dtype=np.int64)
    _check_params(a, t, v)
    rows = a.tolist()
    n, k = len(rows), len(rows[0])
    res = Result(t=t, v=v, n=n, k=k, column_sets=comb(k, t))
    full = v**t
    for cols in combinations(range(k), t):
        seen = set()
        for r in rows:
            tup = tuple(r[c] for c in cols)
            if WILD not in tup:
                seen.add(tup)
        if len(seen) < full:
            res.gap_sets += 1
            res.missing_tuples += full - len(seen)
            if len(res.examples) < MAX_EXAMPLES:
                first = next(tup for tup in product(range(v), repeat=t) if tup not in seen)
                res.examples.append((cols, first))
    return res


def _combination_batches(k: int, t: int, batch: int):
    buf = []
    for cols in combinations(range(k), t):
        buf.append(cols)
        if len(buf) == batch:
            yield np.array(buf, dtype=np.int64)
            buf = []
    if buf:
        yield np.array(buf, dtype=np.int64)


def verify(a, t: int, v: int, *, max_cells: int = 1 << 24) -> Result:
    """Fast checker: encode each row's t-tuple as an integer and count with bincount.

    Column sets are processed in batches of B so the N x B index matrix stays under
    ``max_cells`` entries. Each column set gets its own block of v^t bins (plus one spill bin
    for rows with a don't-care); a column set has a gap iff some bin in its block is empty.
    """
    a = np.asarray(a, dtype=np.int64)
    _check_params(a, t, v)
    n, k = a.shape
    full = v**t
    res = Result(t=t, v=v, n=n, k=k, column_sets=comb(k, t))
    weights = v ** np.arange(t - 1, -1, -1, dtype=np.int64)  # big-endian digits
    wild = a == WILD
    has_wild = bool(wild.any())
    a0 = np.where(wild, 0, a)
    block = full + 1  # last bin of each block collects rows with a don't-care
    batch = max(1, min(max_cells // max(n, 1), (1 << 26) // block))

    for cols in _combination_batches(k, t, batch):
        b = cols.shape[0]
        # idx[r, j] = tuple code of row r on column set j
        idx = np.einsum("rjt,t->rj", a0[:, cols], weights)
        if has_wild:
            idx = np.where(wild[:, cols].any(axis=2), full, idx)
        idx += np.arange(b, dtype=np.int64) * block
        counts = np.bincount(idx.ravel(), minlength=b * block).reshape(b, block)[:, :full]
        covered = np.count_nonzero(counts, axis=1)
        gaps = np.flatnonzero(covered < full)
        if gaps.size:
            res.gap_sets += int(gaps.size)
            res.missing_tuples += int((full - covered[gaps]).sum())
            for g in gaps[: MAX_EXAMPLES - len(res.examples)]:
                code = int(np.flatnonzero(counts[g] == 0)[0])
                tup = tuple(int(code // v**p % v) for p in range(t - 1, -1, -1))
                res.examples.append((tuple(int(c) for c in cols[g]), tup))
    return res

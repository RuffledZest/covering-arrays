"""Multi-starter cyclic ("orbit-starter") arrays (Phase 5a). Definitions and proof: docs/proofs/orbit-starter.md.

Columns are Z_n x {0..o-1} plus f fixed columns; column index of (a, j) is j*n + a, and fixed column l is
o*n + l. Row (i, g, h) has entry x_i((-g).kappa) + h in column kappa, for h in H (H = Z_v if `develop`, else
{0}); `const` appends the v constant rows. N = s*n*|H| + v*const, k = o*n + f.

This module only builds arrays. Whether they cover is decided by the CA verifiers (and searched for by
ca/search/orbit_sat.py).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Form:
    t: int
    v: int
    n: int
    o: int = 1
    f: int = 0
    s: int = 1
    develop: bool = True  # H = Z_v (True) or {0}
    const: bool = False

    @property
    def k(self) -> int:
        return self.o * self.n + self.f

    @property
    def N(self) -> int:
        return self.s * self.n * (self.v if self.develop else 1) + (self.v if self.const else 0)

    def label(self) -> str:
        return (f"t{self.t} v{self.v} n{self.n} o{self.o} f{self.f} s{self.s} "
                f"H={'Zv' if self.develop else '0'} c{int(self.const)}")

    def act(self, g: int, col: int) -> int:
        """Column index of g.kappa for kappa = col."""
        if col >= self.o * self.n:
            return col
        j, a = divmod(col, self.n)
        return j * self.n + (a + g) % self.n


def build(form: Form, starters: list[list[int]] | np.ndarray) -> np.ndarray:
    x = np.asarray(starters, dtype=np.int64).reshape(form.s, form.k)
    if x.min() < 0 or x.max() >= form.v:
        raise ValueError("starter symbols must be in 0..v-1")
    H = range(form.v) if form.develop else range(1)
    rows = []
    for i in range(form.s):
        for g in range(form.n):
            base = np.array([x[i, form.act(-g, c)] for c in range(form.k)], dtype=np.int64)
            for h in H:
                rows.append((base + h) % form.v)
    if form.const:
        rows.extend(np.full(form.k, u, dtype=np.int64) for u in range(form.v))
    return np.vstack(rows)

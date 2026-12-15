"""Simulated-annealing search for small covering perfect hash families (exploration tool).

Finds an n x k (S)CPHF over GF(q) for strength t: every t-set of columns must be nonsingular in
at least one row (see ca.constructions.cphf). docs/METHOD.md allows search for small ingredients; every
result is re-checked by ca.constructions.cphf.uncovered_sets and by both CA verifiers after expansion.

Vectors: SCPHF vectors are (1, h_1, ..., h_{t-1}), i.e. points of the affine space AG(t-1, q);
CPHF vectors are nonzero and normalised (first nonzero coordinate 1), i.e. points of PG(t-1, q),
since scaling never changes which t-sets are nonsingular. Within a row all vectors are distinct
(a repeated vector makes every t-set through both columns singular in that row).

Move: pick an uncovered t-set, one of its columns c and a row r at random; either give (r, c) an
unused vector or swap it with another column's vector in row r. Accept by the Metropolis rule on the
number of uncovered t-sets, with geometric cooling and restarts of the temperature.
"""

from __future__ import annotations

import math
import time
from dataclasses import dataclass
from itertools import combinations, product

import numpy as np

from ca.constructions.cphf import det_batch
from ca.gf import GF


def candidates(q: int, t: int, sherwood: bool) -> np.ndarray:
    if sherwood:
        return np.array([(1, *tail) for tail in product(range(q), repeat=t - 1)], dtype=np.int64)
    vecs = []
    for v in product(range(q), repeat=t):
        nz = [x for x in v if x]
        if nz and nz[0] == 1:
            vecs.append(v)
    return np.array(vecs, dtype=np.int64)


@dataclass
class SearchResult:
    H: np.ndarray | None
    uncovered: int
    best_uncovered: int
    steps: int
    seconds: float
    seed: int


def search(q: int, t: int, k: int, n: int, *, sherwood: bool, seed: int, max_steps: int = 2_000_000,
           time_limit: float = 600.0, t0_temp: float = 2.0, cooling: float = 0.9995,
           reheat_every: int = 20_000) -> SearchResult:
    F = GF(q)
    rng = np.random.default_rng(seed)
    cand = candidates(q, t, sherwood)
    C = len(cand)
    if C < k:
        raise ValueError(f"only {C} distinct vectors for {k} columns")
    sets = np.array(list(combinations(range(k), t)), dtype=np.int64)
    idx_c = [np.flatnonzero((sets == c).any(axis=1)) for c in range(k)]

    choice = np.array([rng.permutation(C)[:k] for _ in range(n)])  # n x k, distinct per row
    used = [set(row.tolist()) for row in choice]
    ns = np.array([det_batch(F, cand[choice[r]][sets]) != 0 for r in range(n)])
    cov = ns.sum(axis=0)
    unc = int((cov == 0).sum())
    best = unc
    temp = t0_temp
    start = time.perf_counter()

    def eval_row(r: int, row_choice: np.ndarray, ii: np.ndarray) -> np.ndarray:
        return det_batch(F, cand[row_choice][sets[ii]]) != 0

    step = 0
    for step in range(1, max_steps + 1):
        if unc == 0:
            return SearchResult(cand[choice], 0, 0, step, time.perf_counter() - start, seed)
        if step % 512 == 0 and time.perf_counter() - start > time_limit:
            break
        s = sets[rng.choice(np.flatnonzero(cov == 0))]
        c = int(rng.choice(s))
        r = int(rng.integers(n))
        new = choice[r].copy()
        if rng.random() < 0.5 and len(used[r]) < C:
            j = int(rng.integers(C))
            while j in used[r]:
                j = int(rng.integers(C))
            new[c] = j
            ii = idx_c[c]
            swap = None
        else:
            c2 = int(rng.integers(k))
            if c2 == c:
                continue
            new[c], new[c2] = new[c2], new[c]
            ii = np.union1d(idx_c[c], idx_c[c2])
            swap = c2
        new_ns = eval_row(r, new, ii)
        new_cov = cov[ii] - ns[r, ii] + new_ns
        delta = int((new_cov == 0).sum()) - int((cov[ii] == 0).sum())
        if delta <= 0 or rng.random() < math.exp(-delta / temp):
            if swap is None:
                used[r].discard(int(choice[r, c]))
                used[r].add(int(new[c]))
            choice[r] = new
            cov[ii] = new_cov
            ns[r, ii] = new_ns
            unc += delta
            best = min(best, unc)
        temp = max(0.05, temp * cooling)
        if step % reheat_every == 0:
            temp = t0_temp
    return SearchResult(None, unc, best, step, time.perf_counter() - start, seed)

"""Instance lists for the Phase 5a targets (docs/phase-5a/plan.md). Each instance is an orbit-starter Form
whose N is at most the current best (snapshot or Smolen) for its k, so a SAT answer matches or improves it.
Ordered most-promising first: largest N / current-best (closest to the table), then smallest encoding."""

from __future__ import annotations

from ca.constructions.orbit_starter import Form
from ca.records import current_best
from ca.search.orbit_sat import encoding_size

# Our own saved candidates below both tables (not in either). A form only counts as an improvement if it beats
# these too; N = 63 at k = 21 is a match of our own candidate (arrays/cyclic_starter_B_n20).
OWN_CANDIDATES = {(3, 21, 3): 63}


def best_n(t: int, k: int, v: int) -> int | None:
    best = current_best(t, k, v)
    own = OWN_CANDIDATES.get((t, k, v))
    vals = [x for x in (best.N if best else None, own) if x is not None]
    return min(vals) if vals else None


def forms(t, v, s_set, o_set, f_set, c_set, develop_set, k_range, n_min=2):
    out = []
    for s in s_set:
        for o in o_set:
            for f in f_set:
                for c in c_set:
                    for dev in develop_set:
                        for n in range(n_min, max(k_range) + 1):
                            F = Form(t, v, n, o, f, s, dev, c)
                            if F.k < max(t + 1, min(k_range)) or F.k > max(k_range) or F.N < v ** t:
                                continue
                            best = best_n(t, F.k, v)
                            if best is None or F.N > best:
                                continue
                            out.append((F, best))
    return out


def ordered(items):
    rows = []
    for F, best in items:
        nv, nc = encoding_size(F)
        rows.append((F, best, nv, nc))
    rows.sort(key=lambda r: (-r[0].N / r[1], r[3]))
    return rows


TARGETS = {
    # T1: two-starter forms, t = 3, v = 3 (o >= 2 so that N/k < 3 is possible; o = 1 gives N/k = 6)
    "T1": dict(t=3, v=3, s_set=[2], o_set=[2, 3, 4], f_set=[0, 1], c_set=[False, True], develop_set=[True],
               k_range=range(10, 61)),
    # T1b: one-starter forms with several column orbits, t = 3, v = 3 (Phase 4 did o = 1 only)
    "T1b": dict(t=3, v=3, s_set=[1], o_set=[2, 3, 4, 5, 6], f_set=[0, 1], c_set=[False, True],
                develop_set=[True], k_range=range(10, 61)),
    # T2: v = 4, 5, 6, one-starter then two-starter
    "T2-v4-s1": dict(t=3, v=4, s_set=[1], o_set=[1, 2, 3, 4], f_set=[0, 1], c_set=[False, True],
                     develop_set=[True], k_range=range(7, 61)),
    "T2-v5-s1": dict(t=3, v=5, s_set=[1], o_set=[1, 2, 3, 4], f_set=[0, 1], c_set=[False, True],
                     develop_set=[True], k_range=range(7, 61)),
    "T2-v6-s1": dict(t=3, v=6, s_set=[1], o_set=[1, 2, 3, 4], f_set=[0, 1], c_set=[False, True],
                     develop_set=[True], k_range=range(5, 61)),
    "T2-v4-s2": dict(t=3, v=4, s_set=[2], o_set=[1, 2, 3, 4], f_set=[0, 1], c_set=[False, True],
                     develop_set=[True], k_range=range(7, 61)),
    "T2-v5-s2": dict(t=3, v=5, s_set=[2], o_set=[1, 2, 3, 4], f_set=[0, 1], c_set=[False, True],
                     develop_set=[True], k_range=range(7, 61)),
    "T2-v6-s2": dict(t=3, v=6, s_set=[2], o_set=[1, 2, 3, 4], f_set=[0, 1], c_set=[False, True],
                     develop_set=[True], k_range=range(5, 61)),
    # T3: cyclic-invariant SAT for the strength-2 ingredient CA(15; 2, k, 3) (and 14 / k = 21 improvements)
    "T3": dict(t=2, v=3, s_set=[1, 2, 3, 4, 5], o_set=[1, 2, 3, 4, 5, 6, 7], f_set=[0, 1, 2],
               c_set=[False, True], develop_set=[True, False], k_range=range(11, 25)),
}


# Reruns (docs/phase-5b/plan.md): forms of earlier targets that a run logged "not run", smallest encoding first.
RERUNS = {"R1": ("T1", "T1b")}


def not_run_rows(tids, runs_csv):
    import csv
    with open(runs_csv, encoding="utf-8") as fh:
        skipped = {(r["target"], r["form"]) for r in csv.DictReader(fh) if r["result"].startswith("not run")}
    rows = [r for tid in tids for r in instances(tid) if (tid, r[0].label()) in skipped]
    rows.sort(key=lambda r: (r[3], r[0].label()))
    return rows


def instances(tid):
    if tid in RERUNS:
        from pathlib import Path
        return not_run_rows(RERUNS[tid], Path(__file__).resolve().parents[2] / "docs" / "phase-5a" / "runs.csv")
    rows = ordered(forms(**TARGETS[tid]))
    if tid == "T3":  # only the 14- and 15-row ingredient sizes
        rows = [r for r in rows if r[0].N in (14, 15)]
    return rows

"""Would fusing current v = 7, 8, 9 records down to v = 6 beat the current v = 6 records?

Fusion turns a CA(N; t, k, v) into a CA(N - 2; t, k, v - 1), so fusing a v-record f times gives
N - 2f at v - f. This compares, for t = 3, 4 and every k in the table's range, the bound
best(t, k, 6 + f) - 2f with best(t, k, 6). It is a table-level bound: it assumes the v = 7..9 arrays
are available, which for many entries they are not.

Writes docs/phase-2/fuse_v6.csv (one row per (t, k) where a fused bound is <= the v = 6 record).
Usage: python scripts/fuse_analysis.py
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ca.records import best_known, entries  # noqa: E402

OUT = ROOT / "docs" / "phase-2" / "fuse_v6.csv"


def main() -> int:
    hits = []
    for t in (3, 4):
        kmax = entries(t, 6)[-1].k
        ks = sorted({e.k for v in (6, 7, 8, 9) for e in entries(t, v) if e.k <= kmax} | {t + 1})
        best_gap = {}
        for k in ks:
            six = best_known(t, k, 6)
            if six is None:
                continue
            for f in (1, 2, 3):
                src = best_known(t, k, 6 + f)
                if src is None:
                    continue
                bound = src.N - 2 * f
                gap = bound - six.N
                best_gap[f] = min(best_gap.get(f, (10**9,)), (gap, k))
                if gap <= 0:
                    hits.append({"t": t, "k": k, "v6_N": six.N, "v6_source": six.source,
                                 "from_v": 6 + f, "fuse_steps": f, "fused_N": bound,
                                 "src_source": src.source, "gain": -gap})
        for f, (gap, k) in sorted(best_gap.items()):
            print(f"t={t}: fusing v={6 + f} records {f}x: closest approach {gap:+d} rows (at k={k})")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        fields = ["t", "k", "v6_N", "v6_source", "from_v", "fuse_steps", "fused_N", "src_source", "gain"]
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(hits)
    print(f"{len(hits)} (t, k) where a fused bound is <= the v=6 record; wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

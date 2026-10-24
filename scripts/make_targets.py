"""Phase 1 analysis: classify Source labels for t = 3-4, v = 3-6 and rank target entries.

Writes to docs/phase-1/:
    label_classification.csv   one row per distinct Source label in the slice (for review)
    family_summary.csv         rows held by each method family, per (t, v)
    targets.csv                ranked entries held by greedy, recursive or hybrid methods

Ranking (documented in docs/phase-1/targets.md):
    tier A  greedy or recursive, confidence "stated", reference year known and < 2015
    tier B  every other greedy / recursive / hybrid entry: 2015 or later, year unknown,
            confidence only "probable" (never enough for tier A on its own), or hybrid
    within a tier: smaller N first (cheaper to attack and to verify), then t, v, k.
Unclassified labels are never targets; they are listed for review instead.

Usage: python scripts/make_targets.py
"""

from __future__ import annotations

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ca.records import entries  # noqa: E402
from ca.sources import FAMILIES, classify  # noqa: E402

OUT = ROOT / "docs" / "phase-1"
SLICE_T = (3, 4)
SLICE_V = (3, 4, 5, 6)
TARGET_FAMILIES = {"greedy", "recursive", "hybrid"}
TIER_A_FAMILIES = {"greedy", "recursive"}
CUTOFF_YEAR = 2015


def tier(c) -> str:
    old = c.year is not None and c.year < CUTOFF_YEAR
    return "A" if c.family in TIER_A_FAMILIES and c.confidence == "stated" and old else "B"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    label_counts: Counter = Counter()
    label_slices: dict[str, set] = defaultdict(set)
    fam_rows = []
    targets = []

    for t in SLICE_T:
        for v in SLICE_V:
            rows = entries(t, v)
            fam = Counter()
            pre = Counter()
            prev = None
            for e in rows:
                c = classify(e.source)
                if c.family == "unmapped":
                    raise SystemExit(f"unmapped label {e.source!r}; extend data/source_map")
                label_counts[e.source] += 1
                label_slices[e.source].add(f"t{t}v{v}")
                fam[c.family] += 1
                if c.year is not None and c.year < CUTOFF_YEAR:
                    pre[c.family] += 1
                if c.family in TARGET_FAMILIES:
                    targets.append({
                        "tier": tier(c), "t": t, "v": v, "k": e.k, "N": e.N,
                        "lower_bound": v**t, "N_over_bound": round(e.N / v**t, 2),
                        "prev_k": prev.k if prev else "", "prev_N": prev.N if prev else "",
                        "family": c.family, "search": c.search, "year": c.year or "",
                        "confidence": c.confidence, "source": e.source,
                        "note": "extends the previous row by one column" if c.base == "Add a factor" else "",
                    })
                prev = e
            fam_rows.append({"t": t, "v": v, "entries": len(rows),
                             **{f: fam.get(f, 0) for f in FAMILIES},
                             **{f"pre{CUTOFF_YEAR}_{f}": pre.get(f, 0) for f in sorted(TARGET_FAMILIES)}})

    targets.sort(key=lambda r: (r["tier"], r["N"], r["t"], r["v"], r["k"]))
    for i, r in enumerate(targets, 1):
        r["rank"] = i

    with open(OUT / "label_classification.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["label", "entries", "slices", "base", "fuse", "postop", "family", "search",
                    "year", "confidence", "report_ref", "reference", "notes"])
        for label, n in sorted(label_counts.items(), key=lambda x: (-x[1], x[0])):
            c = classify(label)
            w.writerow([label, n, " ".join(sorted(label_slices[label])), c.base, c.fuse, c.postop,
                        c.family, c.search, c.year or "", c.confidence, c.report_ref, c.reference,
                        c.notes])

    with open(OUT / "family_summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(fam_rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(fam_rows)

    cols = ["rank", "tier", "t", "v", "k", "N", "lower_bound", "N_over_bound", "prev_k", "prev_N",
            "family", "search", "year", "confidence", "source", "note"]
    with open(OUT / "targets.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(targets)

    tiers = Counter(r["tier"] for r in targets)
    print(f"{sum(label_counts.values())} entries, {len(label_counts)} labels; "
          f"targets: {len(targets)} (tier A {tiers['A']}, tier B {tiers['B']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

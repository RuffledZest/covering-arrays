"""Snapshot lookup: best-known N for (t, k, v), source labels and method families.

Reads data/snapshot/colbourn_catalogue.csv (Nov 2024 Colbourn tables via ca-tools). A row
(t, v, k, N, Source) means "with N runs, up to k columns are achievable". Within each (t, v)
slice the rows form a strict staircase (k and N both increase), so the best-known N for k columns
is the N of the first row with k' >= k.

Command line:
    python -m ca.records best T K V
    python -m ca.records sources T V
    python -m ca.records families T V
"""

from __future__ import annotations

import argparse
import bisect
import csv
import sys
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from ca.sources import classify

CATALOGUE = Path(__file__).resolve().parent.parent / "data" / "snapshot" / "colbourn_catalogue.csv"


@dataclass(frozen=True)
class Entry:
    t: int
    v: int
    k: int
    N: int
    source: str


def _integral(text: str, what: str) -> int:
    x = float(text)
    if not x.is_integer():
        raise ValueError(f"{what}={text!r} is not integral")
    return int(x)


@lru_cache(maxsize=1)
def load(path: Path = CATALOGUE) -> dict[tuple[int, int], tuple[Entry, ...]]:
    """All entries grouped by (t, v), sorted by k. N is stored as '4.0' in the CSV; every value
    must be integral or loading fails."""
    slices: dict[tuple[int, int], list[Entry]] = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            e = Entry(int(row["t"]), int(row["v"]), int(row["k"]), _integral(row["N"], "N"),
                      row["Source"])
            slices.setdefault((e.t, e.v), []).append(e)
    out = {}
    for key, entries in slices.items():
        entries.sort(key=lambda e: e.k)
        for a, b in zip(entries, entries[1:]):
            if not (b.k > a.k and b.N > a.N):
                raise ValueError(f"slice {key} is not a strict staircase at k={a.k}, {b.k}")
        out[key] = tuple(entries)
    return out


def entries(t: int, v: int) -> tuple[Entry, ...]:
    return load().get((t, v), ())


def best_known(t: int, k: int, v: int) -> Entry | None:
    """Best-known entry covering k columns, or None if (t, v) is not tabulated or k is beyond
    the table. For k == t the answer is the trivial array of all v^t tuples."""
    if k < t:
        raise ValueError(f"k={k} must be at least t={t}")
    rows = entries(t, v)
    if not rows:
        return None
    if k == t:
        return Entry(t, v, k, v**t, "trivial (all v^t tuples)")
    i = bisect.bisect_left([e.k for e in rows], k)
    return rows[i] if i < len(rows) else None


def sources(t: int, v: int) -> Counter:
    return Counter(e.source for e in entries(t, v))


def family_summary(t: int, v: int) -> Counter:
    """How many table rows in the (t, v) slice each method family holds."""
    return Counter(classify(e.source).family for e in entries(t, v))


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m ca.records", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("best")
    for name in ("t", "k", "v"):
        b.add_argument(name, type=int)
    for cmd in ("sources", "families"):
        s = sub.add_parser(cmd)
        s.add_argument("t", type=int)
        s.add_argument("v", type=int)
    args = p.parse_args(argv)

    if args.cmd == "best":
        e = best_known(args.t, args.k, args.v)
        if e is None:
            print(f"no entry for t={args.t}, k={args.k}, v={args.v}")
            return 1
        c = classify(e.source)
        print(f"CAN({args.t}, {args.k}, {args.v}) <= {e.N}   (row k'={e.k}; source: {e.source}; "
              f"family: {c.family})")
    elif args.cmd == "sources":
        for label, n in sources(args.t, args.v).most_common():
            print(f"{n:5d}  {label}")
    else:
        for fam, n in family_summary(args.t, args.v).most_common():
            print(f"{n:5d}  {fam}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

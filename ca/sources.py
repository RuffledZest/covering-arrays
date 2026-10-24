"""Classify Colbourn-table Source labels into method families.

The key is data/source_map/source_families.csv, built from Groemping (2026), Report-2026-001,
Appendices A-B and Secs. 5-7. A label is split into a base plus trailing modifiers
("fuse", "postop NCK"), and the base is matched against the key (exact rows first, then regex
rows in file order). Labels with no match get family "unmapped", which is different from
"unclassified" (a label we looked at and could not place with confidence).

Families: algebraic, cphf, recursive, greedy, metaheuristic, hybrid (a construction whose
ingredients come from annealing or another search), transformation, unclassified.
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

MAP_PATH = Path(__file__).resolve().parent.parent / "data" / "source_map" / "source_families.csv"
FAMILIES = ("algebraic", "cphf", "recursive", "greedy", "metaheuristic", "hybrid", "transformation",
            "unclassified")
_MODIFIER = re.compile(r"\s+(fuse|postop NCK)$")


@dataclass(frozen=True)
class Classification:
    label: str
    base: str
    fuse: int
    postop: str  # "" or "NCK"
    family: str
    search: str
    year: int | None
    reference: str
    report_ref: str
    confidence: str  # stated | probable | unclassified | unmapped
    notes: str


def split_modifiers(label: str) -> tuple[str, int, str]:
    base, fuse, postop = label.strip(), 0, ""
    while m := _MODIFIER.search(base):
        if m.group(1) == "fuse":
            fuse += 1
        else:
            postop = "NCK"
        base = base[: m.start()]
    return base, fuse, postop


@lru_cache(maxsize=1)
def load_map(path: Path = MAP_PATH) -> tuple[dict[str, dict], list[tuple[re.Pattern, dict]]]:
    exact, regex = {}, []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["family"] not in FAMILIES:
                raise ValueError(f"unknown family {row['family']!r} for {row['pattern']!r}")
            if row["match"] == "exact":
                if row["pattern"] in exact:
                    raise ValueError(f"duplicate pattern {row['pattern']!r}")
                exact[row["pattern"]] = row
            elif row["match"] == "regex":
                regex.append((re.compile(row["pattern"]), row))
            else:
                raise ValueError(f"bad match type {row['match']!r}")
    return exact, regex


def matching_rows(base: str) -> list[dict]:
    exact, regex = load_map()
    hits = [exact[base]] if base in exact else []
    hits += [row for pat, row in regex if pat.search(base)]
    return hits


def classify(label: str) -> Classification:
    base, fuse, postop = split_modifiers(label)
    hits = matching_rows(base)
    if not hits:
        return Classification(label, base, fuse, postop, "unmapped", "", None, "", "", "unmapped", "")
    row = hits[0]
    return Classification(
        label=label,
        base=base,
        fuse=fuse,
        postop=postop,
        family=row["family"],
        search=row["search"],
        year=int(row["year"]) if row["year"] else None,
        reference=row["reference"],
        report_ref=row["report_ref"],
        confidence=row["confidence"],
        notes=row["notes"],
    )

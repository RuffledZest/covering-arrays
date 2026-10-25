"""Phase 4: save cyclic-starter arrays with provenance.

- CA(45; 3, 14, 3) and CA(51; 3, 16, 3): same sizes as the table's "Cover starter" rows.
- CA(66; 3, 22, 3) (variant C): same size as the table's "Cyclic (Colbourn)" row.
- CA(63; 3, 21, 3): CANDIDATE IMPROVEMENT (table and Smolen: 66). Novelty check complete as far as public
  sources allow (owner's Wayback review of Torres-Jimenez's site, 2026-10-25). Nothing outbound.

Starters come from the exhaustive search (scripts/search_cyclic_starters.py, docs/phase-4/runs.csv). For
A n14, A n16 and B n20 it is the first starter in enumeration order (as in runs.csv; n14 and n16 also by
tests/test_cyclic_starter.py). The runs.csv row for C n22 does not record a starter. The one used is a valid
starter printed by that run (verified), but whether it was the first one printed was not recorded. Usage: python scripts/save_phase4_arrays.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ca.constructions.cyclic_starter import cyclic_starter_array  # noqa: E402
from ca.provenance import save  # noqa: E402

REF = ("Phase 4 exhaustive one-starter cyclic search (ca/search/cyclic_starter.c); construction in "
       "ca/constructions/cyclic_starter.py; AI-assisted (Claude)")
ARRAYS = [
    ("cyclic_starter_A_n14", "01120200221010", "A", None),
    ("cyclic_starter_A_n16", "0121101110200100", "A", None),
    ("cyclic_starter_C_n22", "0112010211012210100000", "C", None),  # reproduces "Cyclic (Colbourn)" 66
    ("cyclic_starter_B_n20", "01210221211222201110", "B",
     "candidate improvement; novelty check complete as far as public sources allow, with caveats (2026-10-25; snapshot, Smolen 55fd905, 62f5015, c63621d: 66). Not submitted; "
     "nothing outbound. See docs/results/CA63_3_21_3.md"),
]


def main() -> int:
    ok = True
    for name, starter, variant, status in ARRAYS:
        a = cyclic_starter_array(starter, 3, variant)
        rec = save(a, 3, 3, name=name, construction=f"one-starter cyclic array, variant {variant}",
                   params={"starter": starter, "variant": variant, "v": 3, "search": "exhaustive, x_0 = 0"},
                   references=[REF], claim_status=status)
        print(f"{name}: CA({rec['N']}; 3, {rec['k']}, 3) verified={rec['verified']} {rec['snapshot']['status']}")
        ok &= rec["verified"]
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

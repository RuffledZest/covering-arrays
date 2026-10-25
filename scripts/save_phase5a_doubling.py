"""Phase 5a follow-up of target T3: rebuild the table's Chateauneuf-Kreher doubling entries for t = 3, v = 3.

CAN(3, 2k, 3) <= CAN(3, k, 3) + 2 CAN(2, k, 3) (ca/constructions/doubling.py). Ingredients, all our own:
- k = 14: CA(45; 3, 14, 3) = arrays/cyclic_starter_A_n14 (Phase 4) and CA(15; 2, 14, 3) = the first 14 columns
  of arrays/orbit_t2_v3_k15_N15_n15o1f0s1h0c0 (Phase 5a T3; column deletion) -> CA(75; 3, 28, 3).
- k = 16: CA(51; 3, 16, 3) = arrays/cyclic_starter_A_n16 and CA(15; 2, 16, 3) =
  arrays/orbit_t2_v3_k16_N15_n5o3f1s3h0c0 -> CA(81; 3, 32, 3).
Both equal the current best (table "Chateauneuf-Kreher doubling"): reproductions, not improvements.
Usage: python scripts/save_phase5a_doubling.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ca.constructions.doubling import ck_double  # noqa: E402
from ca.provenance import save  # noqa: E402
from ca.verify import read_array  # noqa: E402

ARR = ROOT / "arrays"
JOBS = [
    ("ckdouble_t3_v3_k28_N75", "cyclic_starter_A_n14", "orbit_t2_v3_k15_N15_n15o1f0s1h0c0", 14),
    ("ckdouble_t3_v3_k32_N81", "cyclic_starter_A_n16", "orbit_t2_v3_k16_N15_n5o3f1s3h0c0", 16),
]


def main() -> int:
    ok = True
    for name, d3_name, d2_name, k in JOBS:
        d3 = read_array(ARR / f"{d3_name}.txt")
        d2 = read_array(ARR / f"{d2_name}.txt")[:, :k]
        assert d3.shape[1] == k
        a = ck_double(d3, d2, 3)
        rec = save(a, 3, 3, name=name, construction="Chateauneuf-Kreher doubling (Phase 5a T3 follow-up)",
                   params={"d3": f"arrays/{d3_name}.txt", "d2": f"arrays/{d2_name}.txt (first {k} columns)",
                           "k_ingredient": k, "v": 3},
                   references=["M. Chateauneuf, D. L. Kreher, J. Combin. Des. 10 (2002), Thm 4.5; "
                               "ingredients from Phase 4 (cyclic starter) and Phase 5a (orbit-starter SAT); "
                               "AI-assisted (Claude)"],
                   claim_status="reproduced: N equals the current best (table: Chateauneuf-Kreher doubling)")
        print(f"{name}: CA({rec['N']}; 3, {rec['k']}, 3) verified={rec['verified']} {rec['snapshot']['status']}")
        ok &= rec["verified"]
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

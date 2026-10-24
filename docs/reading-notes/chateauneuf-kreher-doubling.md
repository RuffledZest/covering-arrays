# Chateauneuf–Kreher doubling (strength 3)

**Source.** M. Chateauneuf, D. L. Kreher, *On the state of strength-three covering arrays*, J. Combin.
Des. 10 (2002) 217–238, Thm 4.1 (v = 2, the Roux construction) and Thm 4.5 (general v). Also CMTW
(2006) Thm 3.2 and Grömping (2026) Sec. 7.8.1.

**What it gives.** CAN(3, 2k, v) ≤ CAN(3, k, v) + (v − 1) CAN(2, k, v).

**How.** Two side-by-side copies of a strength-3 array, then v − 1 blocks [D2 | D2 + s]. Proof in
`docs/proofs/phase-2-constructions.md` §4.

**Implementation.** `ca/constructions/doubling.py`.

**Which table entries use it.** A script matched every t = 3 "Chateauneuf-Kreher doubling" row
against N3(k/2) + (v − 1) N2(k/2), using the table's own best values as ingredients
(`scripts/phase2_fits.py`, output in `docs/phase-2/fits.md`). **111 of 117** match exactly.
- Three postop-NCK rows are 1–2 rows below the formula, as expected after post-optimisation.
- Three v = 20 rows (k = 36, 38, 40) are 190–380 rows *above* it, meaning the table used older
  ingredients. This is a possible lead, see `docs/phase-4/notes.md`.

Whether we can **build** them depends on having
the ingredient arrays:

| v | k | N | ingredients | built? |
| --- | ---: | ---: | --- | --- |
| 5 | 12 | 225 | Bush OA(125; 3, 6, 5) + Bush OA(25; 2, 6, 5) | ✓ exact |
| 7 | 16 | 637 | Bush + Bush | ✓ exact |
| 8 | 18 | 960 | Bush (first 9 of 10 columns) + Bush OA(64; 2, 9, 8) | ✓ exact |
| 9 | 20 | 1377 | Bush + Bush | ✓ exact |
| 11 | 24 | 2541 | Bush + Bush | ✓ exact |
| 13 | 28 | 4225 | Bush + Bush | not run (size only) |
| 3 | 28–40 | 75–89 | strength-3 arrays from "Cover starter (Colbourn, Torres-Jimenez)", "Torres Jimenez", SA (AG-TJ-H); CA(15; 2, 14–20, 3) from Nurmela tabu | ✗ ingredients unavailable |
| 6 | 12–20 | 463–620 | CA(258; 3, 6, 6) from cross-sum (CKRS), "Torres Jimenez" arrays; Nurmela tabu CA(41–48; 2, …, 6) | ✗ ingredients unavailable |

**Why this matters for Phase 4.** The tier-A doubling targets (t = 3, v = 3 and v = 6) are not
"doubling is weak". They are "doubling of ingredients that are not public". Improving any strength-3
or strength-2 ingredient improves the doubled entry by the same amount (strength 3) or by (v − 1) times
it (strength 2). The t = 3, v = 5, k = 12 entry (225) is a doubled pair of OAs, so the only way to beat
it is a different construction.

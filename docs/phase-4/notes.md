# Phase 4 notes (collected before Phase 4 starts)

## Candidate direction: better small ingredient arrays for the doubling targets

*Added 2026-10-25 at the owner's request, from Phase 2 findings.*

The tier-A doubling targets are the Chateauneuf–Kreher doubling rows at t = 3: v = 3, k = 28–40 and
v = 6, k = 12–20. They match N = N3(k/2) + (v − 1)·N2(k/2) exactly with the table's own ingredient
values (`docs/reading-notes/chateauneuf-kreher-doubling.md`). Those ingredients are **unpublished small
arrays**:

| target | strength-3 ingredient (N3) | strength-2 ingredient (N2) |
| --- | --- | --- |
| CAN(3, 28, 3) ≤ 75 | CA(45; 3, 14, 3), Cover starter (Colbourn, Torres-Jimenez) | CA(15; 2, 14, 3), Nurmela tabu |
| CAN(3, 32, 3) ≤ 81 | CA(51; 3, 16, 3), Cover starter | CA(15; 2, 16, 3), Nurmela tabu |
| CAN(3, 34, 3) ≤ 88 | CA(58; 3, 17, 3), Torres Jimenez | CA(15; 2, 17, 3), Nurmela tabu |
| CAN(3, 40, 3) ≤ 89 | CA(59; 3, 20, 3), SA (AG-TJ-H) | CA(15; 2, 20, 3), Nurmela tabu |
| CAN(3, 12, 6) ≤ 463 | CA(258; 3, 6, 6), cross-sum (CKRS) | CA(41; 2, 6, 6), Nurmela tabu |
| CAN(3, 20, 6) ≤ 620 | CA(380; 3, 10, 6), Torres Jimenez | CA(48; 2, 10, 6), SA (Torres-Jimenez) |

Each saved row in an ingredient improves the doubled entry: one row per strength-3 row saved, v − 1
rows per strength-2 row saved. Even **matching** the ingredients would let us build the records, which
we cannot do today.

**Direction:** build better versions of these ingredients, **with SAT or exact search where the sizes
allow**, and structured search (e.g. cyclic or cover-starter forms that shrink the search space) where
they don't. The v = 3 strength-2 ingredients (CA(15; 2, k, 3), k = 14–20) are small enough for SAT
or CP-SAT. The strength-3 ones (45–59 rows × 14–20 columns over 3 symbols) are at the edge, and a
symmetry assumption (cyclic or starter) is probably needed. Exploration rules from docs/METHOD.md apply:
search is for small ingredients, every result goes through both verifiers, and novelty checks come
before any claim.

## Other leads from Phase 2

- **v = 20 doubling rows above their own formula** (found by the Phase 2 reviewer, re-derived in
  `docs/phase-2/fits.md`): CAN(3, 36/38/40, 20) are 18677, 18753 and 19019 in the table. Doubling the
  snapshot's current best ingredients would give 18487, 18563 and 18639. This is only a gain if the
  ingredient arrays (CAN(3, 18–20, 20) and CAN(2, 18–20, 20)) actually exist as arrays. **Unverified**,
  and outside the t = 3–4, v = 3–6 focus.

- CPHF search: generic annealing got within 2 uncovered triples of the SMC CA(245; 3, 24, 5). An
  exact or SAT formulation of 2-row SCPHFs (determinant constraints, symmetry-broken) may close it.
- Cyclotomy: CAN(3, 128, 6) ≤ 762 is not supported by the cyclotomy construction (we get 768, see
  `docs/reading-notes/cyclotomy.md`). Smolen's table already marks it DISPUTED with a verified 768, so
  this is not an open lead. When picking targets, use Smolen's current values rather than the Nov 2024
  snapshot.

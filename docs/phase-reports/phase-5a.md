# Phase 5a: Extend the cyclic family (orbit-starter forms, cyclic-invariant SAT)

Date: 2026-10-25 · Status: **runs done; report written; review gate pending**

Plan (written, with budgets, before any search): `docs/phase-5a/plan.md`. Form, coverage theorem and encoding
proof: `docs/proofs/orbit-starter.md`. Every instance: `docs/phase-5a/runs.csv` (1,474 rows). Direction set by
the owner: option 3 (extend the cyclic family) with option 2 (cyclic-invariant SAT for CA(15; 2, k, 3)) as a
sub-target. Nothing outbound.

## Summary

- **No improvement.** No instance reached the gate (N < current best); `build/gate/` is empty.
- **T3 (strength 2, v = 3) worked.** Cyclic-invariant SAT found CA(15; 2, k, 3) for k = 11, 12, 13, 15, 16, 18
  and 20 (13 arrays, all matching the table) in under 11 s each, where Phase 4's plain SAT gave UNKNOWN on
  CA(15; 2, 20, 3) after 10 minutes. It also refuted 65 forms, among them all 13 N = 14 forms that finished.
- **Doubling follow-up done.** With T3's arrays and Phase 4's cyclic CA(45; 3, 14, 3) and CA(51; 3, 16, 3), we
  rebuilt the table's Chateauneuf–Kreher entries **CA(75; 3, 28, 3)** and **CA(81; 3, 32, 3)**: reproductions.
- **T1 (two starters, t = 3, v = 3)** rebuilt CA(45; 3, 14, 3) and CA(51; 3, 16, 3) in a new two-starter form and
  refuted 10 forms. Nothing at larger k.
- **T1b and all of T2 (v = 4, 5, 6) settled nothing**: every instance that started ran to its cap (UNKNOWN).
  Part of this is a flaw in my instance order (below), not only the method.
- All budgets held: no instance ran past its cap, no errors, no stray processes after the run.

## Results per target

| target | instances | SAT (match) | UNSAT | UNKNOWN | not run | too large | solver time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| T3: CA(15/14; 2, k, 3) | 99 | 13 | 65 | 21 | 0 | 0 | 22 min |
| T1: two-starter, v = 3 | 121 | 2 | 10 | 60 | 49 | 0 | 119 min |
| T1b: one-starter, o ≥ 2, v = 3 | 188 | 0 | 0 | 30 | 158 | 0 | 60 min |
| T2-v4-s1 | 239 | 0 | 0 | 9 | 230 | 0 | 27 min |
| T2-v5-s1 | 168 | 0 | 0 | 6 | 109 | 53 | 18 min |
| T2-v6-s1 | 100 | 0 | 0 | 3 | 14 | 83 | 15 min |
| T2-v4-s2 | 190 | 0 | 0 | 13 | 161 | 16 | 38 min |
| T2-v5-s2 | 171 | 0 | 0 | 19 | 152 | 0 | 54 min |
| T2-v6-s2 | 198 | 0 | 0 | 4 | 109 | 85 | 20 min |

Solver time is summed over the 3 parallel workers. Wall-clock time stayed within each target's budget (190 min
total, 16:45–19:43).

"UNSAT" means: no array **of that form** exists (with normalisation N2). It is not a lower bound on CAN.
"UNKNOWN" means nothing.

### T3 in detail

- **SAT (all N = 15 = current best):** k = 11, 12 (×4), 13 (×2), 15 (×3), 16, 18, 20. Every one passed our verifier
  and ca-tools' and is saved as `arrays/orbit_t2_v3_k*_N15_*` with provenance ("matched"). All have H = {0}
  (no symbol development); the H = Z₃ forms that finished were all UNSAT.
- **N = 14 (would improve the table for k ≥ 11):** all 13 N = 14 forms that finished were UNSAT (k = 11–16,
  22–24); 2 were UNKNOWN (k = 14, 21). So **no 14-row array exists in any of these finished forms**. This says
  nothing about CA(14; 2, k, 3) in general.
- **N = 15 beyond the table's k:** the forms at k = 21–24 (where the best is 16 or 17) that finished were UNSAT.

### T1 in detail

- SAT: two starters on two orbits of Z₇ (k = 14, N = 45) and Z₈ (k = 16, N = 51), H = Z₃, with constant rows. Both
  match the table; saved as `arrays/orbit_t3_v3_k14_N45_*` and `_k16_N51_*`.
- UNSAT: 10 forms with n = 5–8, among them N = 42 at k = 14 and k = 15, N = 45 at k = 15, N = 48 at k = 17.
- Every other started instance (k ≥ 17, mostly much larger) was UNKNOWN at 120 s.

## Doubling follow-up (no search)

`scripts/save_phase5a_doubling.py` (CAN(3, 2k, 3) ≤ CAN(3, k, 3) + 2·CAN(2, k, 3), `ca/constructions/doubling.py`):

| result | strength-3 ingredient | strength-2 ingredient | table |
| --- | --- | --- | --- |
| CA(75; 3, 28, 3) | `cyclic_starter_A_n14` (45 rows) | first 14 columns of `orbit_t2_v3_k15_N15_n15o1f0s1h0c0` | 75, CK doubling |
| CA(81; 3, 32, 3) | `cyclic_starter_A_n16` (51 rows) | `orbit_t2_v3_k16_N15_n5o3f1s3h0c0` | 81, CK doubling |

Both pass both verifiers; saved as `arrays/ckdouble_t3_v3_k28_N75` and `_k32_N81` ("reproduced"). The next
doubling entry, k = 40 (89 = 59 + 30), would need CA(59; 3, 20, 3), which we do not have (our best at k = 20 is 63).

## What didn't work, and why

1. **v ≥ 4 is beyond this method at these budgets.** The forms that compete with the table at v = 4–6 need
   k ≈ 30–60, so the encodings have 1.4M–5.9M clauses. None finished in 180–300 s, and 237 forms were too large
   to load at all (over 6M clauses). This is a real limit of encoding one clause per orbit of t-sets.
2. **My instance order wasted budget.** The plan ordered instances "closest to the table first" (largest
   N / best). That put the largest-k, largest-encoding forms first, and the budgets ran out on them. Smaller
   forms never started: 18 forms under 200k clauses in T1, 21 in T1b, 16 in T2-v4-s1. In T3, where everything is
   small, the method answered every form within seconds. So for T1b and T2, "UNKNOWN / not run" mostly reflects
   the order and the budget, not a test of the small forms. A rerun ordered by encoding size would be the cheap
   fix; that is a plan change, so it is the owner's call.
3. **H = Z_v (symbol development) never helped at strength 2**: every T3 match had H = {0}.

## Rules check (CLAUDE.md §5)

- Verification: every saved array (15 orbit arrays, 2 doublings) passed our verifier and ca-tools' `ca_verify`
  (exit 0, in the sidecars).
- Provenance: every array has a `.json` sidecar with form, starters, solver, git commit, date and both verifiers'
  results. The 15 orbit arrays were saved during the run, so their sidecars record commit 5effe05 with a dirty
  tree (the run log `runs.csv` was untracked); the code they depend on is all in 5effe05.
- Novelty: nothing is claimed as improved. All results are "matched" or "reproduced".
- Proofs: `docs/proofs/orbit-starter.md` (written before the runs).
- Reproducibility: `python scripts/run_orbit_targets.py T3 T1 T1b T2-v4-s1 T2-v5-s1 T2-v6-s1 T2-v4-s2 T2-v5-s2
  T2-v6-s2` (190 min; which UNKNOWNs finish depends on machine speed), then `python scripts/save_phase5a_doubling.py`.
  SAT answers are deterministic for a given form and solver version.

## Next step (owner's decision)

Options, none started:
1. Rerun T1, T1b and T2-v4 ordered by encoding size (small forms first), to give the small forms a real answer.
   Roughly 60 min; budget to be set in a plan amendment.
2. Strength 2 at other v: cyclic-invariant SAT clearly works for t = 2 (T3). The CK doubling records for v = 4–6
   also need strength-2 ingredients (Phase 4's targets C and D were UNKNOWN with plain SAT).
3. Stop the cyclic line here and move on.
Option 1 from Phase 4 (CA(63; 3, 21, 3) novelty) stays with the owner.

## Review gate (CLAUDE.md §12)

*Pending.*

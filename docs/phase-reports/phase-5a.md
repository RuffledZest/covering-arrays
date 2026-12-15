# Phase 5a: Extend the cyclic family (orbit-starter forms, cyclic-invariant SAT)

Date: 2026-10-25 · Status: **done; review gate passed (fixes below); stopped for the owner**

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
- **T1b and all of T2 (v = 4, 5, 6) settled nothing**: every instance that started was UNKNOWN (killed at its
  cap or at the target deadline). For T1 and T1b part of this is my instance order (below); for v ≥ 4 even
  small forms timed out.
- **UNSAT answers are solver answers, not certificates.** CaDiCaL produced them without a DRAT proof; all 75
  were re-solved with a second solver (Glucose 4), see "UNSAT cross-check".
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

"Too large" counts only the forms the runner reached and skipped. Forms are checked for size only when they
reach the front of the queue, so 212 more forms over 6M clauses are logged as "not run" but could never have run:
**449 forms in all exceed 6M clauses** (over 6M / logged skipped: T2-v4-s1 7 / 0, v5-s1 78 / 53, v6-s1 84 / 83,
v4-s2 48 / 16, v5-s2 88 / 0, v6-s2 144 / 85).

Solver time is summed over the 3 parallel workers; divided by 3 it is within each target's budget (e.g. T1
119 / 3 = 40 ≤ 45, T1b 60 / 3 = 20 ≤ 20). The whole run took 16:45–19:43 (178 min ≤ 190). Per-target wall
clock cannot be re-derived: this run's `runs.csv` has dates but no times. The runner now logs each instance's
start time.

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
- Every other started instance (k ≥ 16, mostly much larger) was UNKNOWN, at the 120 s cap or, for the last
  three (k = 27, 31, 49), at the target deadline after about 52 s.

## Doubling follow-up (no search)

`scripts/save_phase5a_doubling.py` (CAN(3, 2k, 3) ≤ CAN(3, k, 3) + 2·CAN(2, k, 3), `ca/constructions/doubling.py`):

| result | strength-3 ingredient | strength-2 ingredient | table |
| --- | --- | --- | --- |
| CA(75; 3, 28, 3) | `cyclic_starter_A_n14` (45 rows) | first 14 columns of `orbit_t2_v3_k15_N15_n15o1f0s1h0c0` | 75, CK doubling |
| CA(81; 3, 32, 3) | `cyclic_starter_A_n16` (51 rows) | `orbit_t2_v3_k16_N15_n5o3f1s3h0c0` | 81, CK doubling |

Both pass both verifiers; saved as `arrays/ckdouble_t3_v3_k28_N75` and `_k32_N81` ("reproduced"). The next
doubling entry, k = 40 (89 = 59 + 30), would need CA(59; 3, 20, 3), which we do not have (our best at k = 20 is 63).

## What didn't work, and why

1. **v ≥ 4 is beyond this method at these budgets.** The T2 instances that started had 168k–5.9M clauses, and
   none finished in 180–300 s. Small ones failed too: four two-starter v = 4 forms of 168k–220k clauses
   (n = 15, k = 15–16) ran the full 180 s, and v = 5 forms of 1.0M–1.3M clauses also timed out. 449 forms were
   over 6M clauses and could not be loaded at all. This is a real limit of this encoding at v ≥ 4.
2. **My instance order wasted budget, at least for v = 3.** The plan ordered instances "closest to the table
   first" (largest N / best). That put the largest-k, largest-encoding forms first, and the budgets ran out on
   them. Forms under 200k clauses that never started: 18 in T1, 21 in T1b, 16 in T2-v4-s1, 28 in T2-v4-s2, 1 in
   T2-v5-s2. At v = 3 small forms were answered in seconds (T3, and T1's 10 UNSATs), so for T1 and T1b a rerun
   ordered by encoding size would likely settle the small forms. For v = 4 the evidence above suggests it may
   not. A rerun is a plan change, so it is the owner's call.
3. **H = Z_v (symbol development) never helped at strength 2, within T3's box**: every T3 match had H = {0},
   and all 26 H = Z₃ instances in T3 were UNSAT.

## UNSAT cross-check

`scripts/crosscheck_unsat.py` re-solved all 75 UNSAT forms (65 in T3, 10 in T1) with Glucose 4 (python-sat), hard
stop 300 s each: **all 75 UNSAT, no disagreement**, the slowest in 268 s (`docs/phase-5a/unsat_crosscheck.csv`).
Two independent solvers agreeing is strong evidence but still not a checked proof; DRAT proofs (small for the
T3 refutations) would need a proof checker such as drat-trim, which is not installed (installing software is
a human gate).

## Rules check (docs/METHOD.md §5)

- Verification: every saved array (15 orbit arrays, 2 doublings) passed our verifier and ca-tools' `ca_verify`
  (exit 0, in the sidecars).
- Provenance: every array has a `.json` sidecar with form, starters, solver, git commit, date and both verifiers'
  results. The 15 orbit arrays record commit 5effe05, clean (the provenance check covers `ca/`, `scripts/`,
  `data/` and `third_party/`). The two doublings were first saved before their script was committed; they were
  regenerated after the review from commit 91f39ce (clean), byte-identical arrays.
- Novelty: nothing is claimed as improved. All results are "matched" or "reproduced".
- Proofs: `docs/proofs/orbit-starter.md` (written before the runs).
- Reproducibility: `python scripts/run_orbit_targets.py T3 T1 T1b T2-v4-s1 T2-v5-s1 T2-v6-s1 T2-v4-s2 T2-v5-s2
  T2-v6-s2` (190 min; which UNKNOWNs finish depends on machine speed), then `python scripts/save_phase5a_doubling.py`.
  SAT answers are deterministic for a given form and solver version.

## Next step (owner's decision)

Options, none started:
1. Rerun T1 and T1b ordered by encoding size (small forms first), to give the small v = 3 forms a real answer.
   Roughly 40 min; budget to be set in a plan amendment. (v = 4 small forms timed out too, so including T2-v4
   is less likely to pay off.)
2. Strength 2 at other v: cyclic-invariant SAT clearly works for t = 2 (T3). The CK doubling records for v = 4–6
   also need strength-2 ingredients (Phase 4's targets C and D were UNKNOWN with plain SAT).
3. Stop the cyclic line here and move on.
Option 1 from Phase 4 (CA(63; 3, 21, 3) novelty) stays with the owner.

## Review gate (docs/METHOD.md §12), 2026-10-25

A fresh reviewer sub-agent got docs/METHOD.md, this report and the repo, but no working notes. It:
- re-derived every number in the per-target table, the T3 and T1 details and the doubling lookups from
  `runs.csv`; all matched;
- ran the tests (364 passed);
- re-verified 8 arrays (both doublings, 6 orbit arrays) with our verifier and ca-tools' (exit 0), and checked all
  17 Phase 5a sidecars (fields, sha256, N, k); all 15 orbit arrays rebuild exactly from their starters;
- re-solved 11 instances (T3 and T1, SAT and UNSAT); all agree with `runs.csv`, including variable and clause
  counts; rebuilt both doublings byte-identically;
- read the proof and the encoding line by line; no unproved step.

**No blockers.** Findings and fixes:

| # | finding | fix |
| --- | --- | --- |
| 1 | "237 too large" understated: 449 forms exceed 6M clauses (212 logged "not run") | Count and per-target split added under the table; plan amendment. |
| 2 | v ≥ 4 clause range wrong (started T2 forms go down to 168k); the "instance order" explanation overreached for v ≥ 4 | Range corrected; small v = 4 / 5 timeouts cited; claim limited to v = 3; next-step option 1 narrowed to T1, T1b. |
| 3 | T1 "k ≥ 17, UNKNOWN at 120 s" wrong (one at k = 16; three cut by the target deadline); same for "ran to its cap" | Reworded: k ≥ 16, "at the cap or the target deadline". |
| 4 | "Under 200k not run" list omitted T2-v4-s2 (28) and T2-v5-s2 (1) | Listed. |
| 5 | Dirty-tree sentence wrong (orbit sidecars say clean) | Corrected. |
| 6 | Doubling sidecars pointed at a commit without their script | Regenerated from 91f39ce (clean), byte-identical arrays. |
| 7 | UNSAT answers not certified | Stated in summary and proof note; all 75 re-solved with Glucose 4, no disagreement (above). DRAT checking not done (needs software install). |
| 8 | `test_sat_answers_are_verified` asserted nothing in its UNSAT branch | Expected status pinned per form (2 SAT, 3 UNSAT); a slow v = 4 form whose status is unknown was replaced. |
| 9 | k = 21 rows: own candidate as best but source "Cyclic (Colbourn)"; a SAT there would have been saved as "matched" although below the table | Runner: anything below the published table goes to the human gate; such rows are labelled "own candidate (novelty check incomplete)". Latent; nothing was SAT there. |
| 10 | Plan stale (111 / 13, 3M threshold); dead `MAX_CLAUSES` | Plan amendment; constant removed. |
| 11 | STATUS.md said "k = 11–20" | Exact list. |
| 12 | Brute force has no t = 3, v = 3 multi-starter case | **Not fixed:** the smallest such form with N ≥ 27 has 3^18 starters, too many to enumerate in a test. Covered indirectly by the kernel test and verified SAT outputs. |
| 13 | Per-target wall clock not re-derivable (no times logged) | Runner logs start times from now on; this run's totals stated as what can be checked. |

## Human gates at the end of the phase

**Stopping for the owner.**
- **Plan change.** Whether to rerun T1 / T1b in size order, or take another direction, is the owner's call.
- **Software install** would be needed for DRAT proof checking (finding 7), if wanted.
- No improvement was found, nothing is outbound, and no budget was exceeded.

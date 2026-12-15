# Phase 5a plan: extend the cyclic family

*Written 2026-10-25, before any Phase 5a search was run. Direction set by the owner (Phases 3–4 approved):
option 3 (extend the cyclic family), with option 2 (cyclic-invariant SAT for the strength-2 ingredient) as a
sub-target. Option 1 (CA(63; 3, 21, 3) novelty) stays with the owner. Nothing outbound.*

## The form, and why SAT is the "exhaustive" engine here

An **orbit-starter form** has s starters on columns Z_n × {o orbits} ∪ {f fixed columns}. Symbols are developed
by H = Z_v (or H = {0}), with optional constant rows. Its parameters are
N = s·n·|H| + v·c and k = o·n + f. Definition, the exact coverage condition, and its proof are in
`docs/proofs/orbit-starter.md` (written first). Phase 4's variants A, B and C are the case s = o = 1.

The ratio N/k ≈ v·s/o decides where a form can compete:
- one starter on one orbit has N ≈ 3k at v = 3, so it only reaches the table up to k ≈ 23;
- forms with s < o have N/k < 3 and could compete at k = 24–60, where the CK-doubling and SA records sit.

**Exhaustive enumeration is out of reach for these:** 3^(s·k) starters, already 3^40 for two starters at
k = 20. So the complete search is a **SAT solve over the starter digits**, with the cyclic symmetry built into
the encoding: one covering clause per orbit of t-sets, and the unknowns are the starters only. This is the
"cyclic-invariant SAT" of option 2, applied to every target.
- **UNSAT** proves that no array of that form exists (normalisation N2 only).
- **SAT** gives starters. The array is built and checked by both verifiers.
- The encoding is validated before any run (`tests/test_orbit_sat.py`):
  - against brute force on 6 small forms, covering one and two starters, fixed columns, H = Z_v and
    H = {0}, and t = 2 and 3 (exact solution counts);
  - against the independent C kernel on the Phase 4 one-starter forms (exact counts: 28, 64, 0, …).

Z₂ × Z₃ ≅ Z₆, so for v = 6 "Z₆ or Z₂ × Z₃" is one choice, not two (proof note, "The form").

## Instances

`ca/search/orbit_targets.py` lists, for each target, every form in its parameter box whose **N is at most the
current best for its k**. The current best is the better of the Nov 2024 snapshot and Smolen's table at commit
62f5015, fetched 2026-10-25 (`data/snapshot/SMOLEN_SOURCE.json`; DISPUTED and FAILED rows excluded). So every
SAT answer is a **match** (N = best) or an **improvement** (N < best). Our own candidate CA(63; 3, 21, 3)
counts as the best at k = 21 (`OWN_CANDIDATES`), so N = 63 there is a match of our candidate, and only N < 63
would stop the run. Instances are ordered closest to the
table first (largest N / best), then by encoding size.

| target | what | box | instances (improve / too large) |
| --- | --- | --- | --- |
| T1 | two-starter, t = 3, v = 3 | s = 2, o = 2–4, f ≤ 1, c ∈ {0, 1}, k = 10–60 | 121 (111 / 13) |
| T1b | one-starter, several orbits, t = 3, v = 3 | s = 1, o = 2–6, f ≤ 1, k = 10–60 | 188 (188 / 0) |
| T2-v4-s1, v5-s1, v6-s1 | one-starter, t = 3, v = 4, 5, 6 | s = 1, o = 1–4, f ≤ 1, k ≤ 60 | 239, 168, 100 |
| T2-v4-s2, v5-s2, v6-s2 | two-starter, t = 3, v = 4, 5, 6 | s = 2, o = 1–4, f ≤ 1, k ≤ 60 | 190, 171, 198 |
| T3 | CA(15; 2, k, 3) and CA(14; 2, k, 3) | t = 2, v = 3, s ≤ 5, o ≤ 7, f ≤ 2, H ∈ {Z₃, 0}, k = 11–24, N ∈ {14, 15} | 99 (33 / 0) |

- **T1b is an addition.** The owner's item 1 is two-starter forms. One starter on o ≥ 2 orbits is the other
  way to get N/k < 3 at v = 3; Phase 4 tried only o = 1. It has its own small budget.
- For v = 4, 5, 6, one-starter forms need k ≳ v² (N ≥ v³), so the v ranges go to k = 60.
- "Too large": encodings over 6M clauses (about 750 MB in CaDiCaL) are logged as skipped. Most of v = 6 is in
  this group; this is a known limit of the method, not a result.

## Budgets (hard stops, total per target; `scripts/run_orbit_targets.py` BUDGETS must match)

| target | total budget | per-instance cap |
| --- | ---: | ---: |
| T1 | 45 min | 120 s |
| T1b | 20 min | 120 s |
| T2-v4-s1 / v5-s1 / v6-s1 | 15 / 15 / 15 min | 180 / 180 / 300 s |
| T2-v4-s2 / v5-s2 / v6-s2 | 20 / 20 / 20 min | 180 / 180 / 300 s |
| T3 | 20 min | 60 s |
| **total** | **190 min** (wall clock) | |

- Three solver processes run in parallel. Their clauses must sum to at most 8M, about 1 GB; the machine has
  16 cores and 4 GB free.
- Each instance is killed at min(start + cap, target deadline). Each target ends at its deadline, and
  unstarted instances are logged "not run". Every child has a watchdog process (lesson from Phase 4).
- Run order: T3, T1, T1b, T2-v4-s1, T2-v5-s1, T2-v6-s1, T2-v4-s2, T2-v5-s2, T2-v6-s2. T3 goes first because
  it is cheapest and directly serves the CK-doubling targets.
- **Follow-up of T3, no search:** if CA(15; 2, 14, 3) and/or CA(15; 2, 16, 3) are found, double them with our
  CA(45; 3, 14, 3) and CA(51; 3, 16, 3). That would rebuild the CK records CA(75; 3, 28, 3) and CA(81; 3, 32, 3),
  verify them, and save them as reproductions.

## Rules

- **Any SAT answer with N < current best stops everything** (docs/METHOD.md §12 human gate).
  - The runner kills all jobs and writes the array to `build/gate/`.
  - Then: both verifiers, and the full §5 novelty check (snapshot, Smolen, quick arXiv/GitHub search). Then
    stop for the owner.
- Matches are saved to `arrays/` with provenance ("matched").
- Every instance is logged in `docs/phase-5a/runs.csv`, including skipped and not-run instances.
- After the runs: `docs/phase-reports/phase-5a.md`, the §12 review gate, and an update to `docs/STATUS.md`.

## Amendments (after the runs, review gate 2026-10-25; the text above is unchanged)

- T1's instance count is 121 with **110** "improve" rows, not 111: commit 5effe05 (before the runs) made N = 63 at
  k = 21 a match of our own candidate. "13 too large" used a 3M-clause threshold from an earlier draft; the runner
  uses 6M (`INSTANCE_CLAUSES`), and T1 had none over it. The unused `MAX_CLAUSES` constant was removed.
- "Too large" is checked only when a form reaches the front of the queue, so forms over 6M that were never
  reached are logged "not run". The report gives the full count (449).
- The runner now sends a SAT answer below the **published** table to the human gate even when it only matches
  our own candidate, and labels such rows' source "own candidate (novelty check incomplete)". It logs each
  instance's start time in `date`.
- UNSAT answers were cross-checked with Glucose 4 (`scripts/crosscheck_unsat.py`), which was not in the plan.

# Phase 4: Extend — ingredient arrays for the CK-doubling targets

Date: 2026-10-25 · Status: **done; review gate passed (fixes below); stopped for the owner**

Plan (written before any search): `docs/phase-4/plan.md`. Every run: `docs/phase-4/runs.csv`.
Direction (set by the owner): build ingredient arrays as good as or better than those behind the tier-A
Chateauneuf–Kreher doubling targets, CAN(3, 2k, v) ≤ CAN(3, k, v) + (v − 1)·CAN(2, k, v).

## Summary

- **Target A** (exhaustive one-starter cyclic search, t = 3, v = 3): complete for every n it planned.
  - Built arrays of the same sizes as the table's unpublished "Cover starter (Colbourn, Torres-Jimenez)" entries, CA(45; 3, 14, 3) and
    CA(51; 3, 16, 3), and "Cyclic (Colbourn)" CA(66; 3, 22, 3).
  - Found **CA(63; 3, 21, 3)**, 3 rows below the snapshot and Smolen's table (66). Saved as a **candidate
    improvement, novelty check incomplete** (`docs/results/CA63_3_21_3.md`). No downstream table entry improves.
- **Targets B–D** (SAT for the strength-2 ingredients): **all six runs UNKNOWN** at their hard deadlines.
  Nothing matched, improved or refuted. A negative result for plain SAT at these budgets.
- **E** skipped (A already gave CA(45; 3, 14, 3)); **F** not attempted.

## Target A: exhaustive one-starter cyclic search

Construction and variants: `ca/constructions/cyclic_starter.py`. The exact condition the search checks,
and the proof that it is equivalent to strength 3, are in `docs/proofs/cyclic-starter.md`. The proof
is checked against the verifier on every starter for v = 2, n = 5–7 and v = 3, n = 5–6, on random v = 3
starters, and on the known v = 3 starters with every single-symbol change (`tests/test_cyclic_starter.py`).

Results (variant A: Z_n, N = 3n + 3; B: Z_n + ∞, N = 3n + 3, k = n + 1; C: Z_n, N = 3n):

| n | A (k = n) | B (k = n + 1) | table at A's k / B's k |
| ---: | --- | --- | --- |
| 6–13 | none | none | — |
| 14 | **28 starters, N = 45** (= table) | none | 45 / 51 |
| 15 | none | none | 51 / 51 |
| 16 | **64 starters, N = 51** (= table) | none | 51 / 58 |
| 17–18 | none | none | 58–59 / 59 |
| 19 | 114, N = 60 (table 59) | 114, N = 60 (table 59) | 59 / 59 |
| 20 | 960, N = 63 (table 59) | **32 starters, N = 63, k = 21 (table 66)** | 59 / 66 |
| 21 | — | none (tests the k = 22 entry) | — / 66 |

Variant C: none at n = 21; 440 starters at n = 22, giving CA(66; 3, 22, 3) = the table's "Cyclic (Colbourn)".

Saved with provenance: `arrays/cyclic_starter_A_n14`, `_A_n16`, `_C_n22` (reproductions) and `_B_n20`
(candidate). All pass our verifiers and ca-tools'.

**Budget.** Target A's planned n took about 8 of 30 minutes. The later novelty runs (variant C, n = 21 and
22) had a 40-minute budget and went **27 s over** it, because the budget was enforced only per run. This
session's SAT runs use a hard stop (below).

## Targets B–D: SAT

Encoding (`ca/search/sat_ca.py`): one-hot cells; for every column pair and every symbol pair, one auxiliary
variable per row (implying the two cells) and a clause that some row shows the pair. Symmetry breaking:
row 0 all zeros, column 0 non-decreasing. Tested to find known arrays and refute known-impossible sizes
(`tests/test_sat_ca.py`). Solver: CaDiCaL 1.5.3 via python-sat 1.9.dev17, default settings, one core.

| run | instance | kind | vars / clauses | budget | result |
| --- | --- | --- | ---: | ---: | --- |
| B1 | CA(15; 2, 20, 3) | match (table 15) | 26,550 / 54,272 | 10 min | UNKNOWN (killed at 600 s) |
| B2 | CA(14; 2, 11, 3) | improve (table 15) | 7,392 / 15,021 | 20 min | UNKNOWN (killed at 1200 s) |
| C1 | CA(41; 2, 6, 6) | match (table 41) | 23,616 / 49,362 | 15 min | UNKNOWN (killed at 900 s) |
| C2 | CA(40; 2, 6, 6) | improve (table 41) | 23,040 / 48,171 | 20 min | UNKNOWN (killed at 1200 s) |
| D1 | CA(48; 2, 10, 6) | match (table 48) | 80,640 / 165,535 | 15 min | UNKNOWN (killed at 900 s) |
| D2 | CA(47; 2, 10, 6) | improve (table 48) | 78,960 / 162,120 | 20 min | UNKNOWN (killed at 1200 s) |

Smolen's table (checked 2026-10-25) has the same values as the snapshot for all four sizes.

**What this means.** Nothing: UNKNOWN is neither an array nor a lower bound. Plain SAT with only these two
symmetry-breaking rules did not *rebuild* the table's 15-, 41- and 48-row arrays in 10–15 minutes. That is
one solver, default settings, one encoding and no restarts, so it shows little about SAT in general, but it
is far from improving them. (The table's arrays came from tabu search and annealing, per their source labels.) Better next attempts would add structure (e.g. a cyclic or group-invariant form,
as in target A, which worked) or stronger symmetry breaking (lexicographic row/column order), not more
time.

**Budgets: enforced, and how.** Each run was a child process killed at its deadline, with per-target
totals B 30, C 35, D 35 min (`scripts/run_sat_targets.py`). Every logged run ended within 0.4 s of its
budget, and targets B and D stayed within their totals. **Target C did not:** besides its full 35 minutes,
the aborted first C1 used solver time that the budget did not count. That was about 685 s of CPU from the orphan
below, plus the minutes before the pause. Wall time was not recorded; the laptop slept part of the time.
The budget is enforced per invocation of the runner, and the rerun started C's budget afresh. Two findings:
- **The solver's own time limit never worked.** `solve_limited` with an interrupt timer did not stop
  CaDiCaL: a 5 s budget was still running after 120 s. All six runs ended by the kill. The likely cause is
  that the solver holds Python's GIL for the whole solve, so the timer thread never runs. The reviewer
  tested this: a thread printing every 2 s printed once before `solve_limited` and never during it (15 s,
  CA(14; 2, 11, 3)). A watchdog thread failed for the same reason (next point). Without the hard stop, these runs would have had no budget at all.
- **An orphaned solver.** The owner paused the session during C1. I killed the runner, but its solver child
  was left running (about 685 s of CPU) and was only found and killed at the start of the rerun, about
  1–2 minutes after the rerun's C1 had started. Its result was never read. I had told the owner that no
  processes were left; **that was wrong.** Fix: each child now starts a separate watchdog process that kills
  it 5 s after its deadline (a watchdog thread does not run while the solver holds the GIL). Tested by
  starting a child with no parent supervision (`test_orphaned_child_exits_by_itself`).

Regenerate: `python scripts/run_sat_targets.py B C D` (about 100 min).

## What worked, what didn't

- **Worked:** structure. The one-starter cyclic search matched the sizes of three unpublished table entries
  and found the CA(63; 3, 21, 3) candidate. Its answers per size are exhaustive for this one-starter form at
  v = 3, given the kernel (now tested against an independent count, below). Each n took
  seconds to minutes, up to 31 minutes for variant C at n = 22.
- **Didn't:** generic SAT on the strength-2 ingredients. Six UNKNOWNs, 100 minutes.
- **The doubling targets are not improved.** For v = 3 we can now *rebuild* the k = 28 and 32 doubling
  records' strength-3 ingredients (45, 51), but not their strength-2 ingredient CA(15; 2, k, 3), which SAT
  did not find. For v = 6 nothing was built.

## Next step (owner's decision)

Options, none started:
1. Close the CA(63; 3, 21, 3) novelty question (Torres-Jimenez repository, or asking Colbourn — outbound,
   owner only), then decide on submission to Smolen's collection (Phase 5, owner only).
2. Cyclic / group-invariant SAT for the strength-2 ingredients (the structure that worked in A).
3. Extend the cyclic family: two starters, or v = 4–6.

## Regenerating Phase 4

```
python scripts/build_c.py                       # verifiers + cyclic kernel (WSL gcc on Windows)
python scripts/search_cyclic_starters.py 6 20   # target A (~8 min); novelty runs: see the script's docstring
python scripts/save_phase4_arrays.py            # 4 cyclic arrays + provenance
python scripts/run_sat_targets.py B C D         # targets B-D (~100 min, hard stops)
python -m pytest tests/test_cyclic_starter.py tests/test_sat_ca.py
```

## Review gate (docs/METHOD.md §12), 2026-10-25

A fresh reviewer sub-agent got docs/METHOD.md, this report and the repo, but no working notes. It:
- ran the tests (327 passed);
- rebuilt the kernel and re-ran A/B/C for n up to 20 (excluding the long novelty runs). All counts and first
  starters match `runs.csv`;
- checked every table value against `best_known` and all six SAT encoding sizes against `encode`;
- re-verified the 4 cyclic arrays and 6 random others with our verifiers and ca-tools' (C and Python), and
  checked their sidecars;
- read the cyclic proof line by line and found no unproved step affecting the theorem.

**No blockers.** Findings and fixes:

| # | finding | fix |
| --- | --- | --- |
| 1 | "No target ran over" was false for C (aborted run plus orphan uncounted). The runner's docstring overclaimed. | Budget paragraph rewritten (C exceeded). Docstring now says "per invocation". |
| 2 | `CA63_3_21_3.md` pointed to the plan for the proof and called "adding a constant" a B symmetry | Points to `docs/proofs/cyclic-starter.md`. B normalisation is now by rotation. |
| 3 | The C kernel itself was untested (tests checked a Python re-implementation) | `test_c_kernel_matches_python`: kernel counts and first starters for A/B/C at n = 12, 13, 14, 16 equal an independent numpy count. Every printed starter verifies. |
| 4 | Not regenerable in one command: kernel not built by `build_c.py`; novelty runs had no script; C n22 starter unrecorded | `build_c.py` builds the kernel. The search script takes `--variants/--target/--budget-min` and documents each run. The C n22 starter provenance gap is stated in `save_phase4_arrays.py`. |
| 5 | Orphan test only checked "stopped" | Now also asserts exit code 9 (killed) and that nothing was sent. |
| 6 | GIL explanation hedged though testable | The reviewer's experiment is cited. |
| 7 | SAT tests used the unenforced soft budget (could hang) | The tests use `solve_hard`. |
| 8 | Proof wording: "every a must be considered"; contradictory constant-shift bullet; x_∞ = 0 WLOG not shown | Fixed: a ≤ n/2 suffices (bijection given); the shift is a symmetry for A and C only; the x_∞ relabelling is shown. |
| 9 | Overstated wording ("cannot even rebuild", "reproduced … exactly", uncited literature claim, "definitive") | Reworded. |
| 10 | Plan drift (k range, novelty runs, B symmetry) | Amendments section added to `plan.md`. The original text is kept. |
| 11 | Small nits (kernel usage string, docstrings pointing to the plan) | Fixed. |

## Human gates at the end of the phase

**Stopping for the owner.** These apply:
- **After every 2 phases.** The owner last reviewed the end of Phase 2, and this is the end of Phase 4.
- **A task ran past its stated budget.** Target C's budget was exceeded by the aborted run (finding 1).
  Target A's novelty runs went 27 s over.
- **The CA(63; 3, 21, 3) candidate** is still a claimed improvement over a record, pending the incomplete
  novelty check. Nothing is outbound.

## Owner decisions (2026-10-25)

Phases 3–4 approved. Next: Phase 5a, "extend the cyclic family" (option 3), with cyclic-invariant SAT for the
strength-2 ingredient (option 2) as a sub-target. Option 1 (CA(63; 3, 21, 3) novelty) stays with the owner.
No outbound actions.

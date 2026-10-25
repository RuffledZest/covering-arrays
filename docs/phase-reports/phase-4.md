# Phase 4: Extend — ingredient arrays for the CK-doubling targets

Date: 2026-10-25 · Status: **done; review gate below; stopped for the owner**

Plan (written before any search): `docs/phase-4/plan.md`. Every run: `docs/phase-4/runs.csv`.
Direction (set by the owner): build ingredient arrays as good as or better than those behind the tier-A
Chateauneuf–Kreher doubling targets, CAN(3, 2k, v) ≤ CAN(3, k, v) + (v − 1)·CAN(2, k, v).

## Summary

- **Target A** (exhaustive one-starter cyclic search, t = 3, v = 3): complete for every n it planned.
  - Reproduced the table's unpublished "Cover starter (Colbourn, Torres-Jimenez)" sizes CA(45; 3, 14, 3) and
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
symmetry-breaking rules cannot even *rebuild* the table's 15-, 41- and 48-row arrays in 10–15 minutes,
so it is far from improving them. That matches the literature's experience (these ingredients came from
tabu search and annealing). Better next attempts would add structure (e.g. a cyclic or group-invariant form,
as in target A, which worked) or stronger symmetry breaking (lexicographic row/column order), not more
time.

**Budgets: enforced, and how.** Each run was a child process killed at its deadline, with per-target
totals B 30, C 35, D 35 min (`scripts/run_sat_targets.py`). Every run ended within 0.4 s of its budget; no
target ran over. Two findings while doing this:
- **The solver's own time limit never worked.** `solve_limited` with an interrupt timer did not stop
  CaDiCaL: a 5 s budget was still running after 120 s. All six runs ended by the kill. The likely cause is
  that the solver holds Python's GIL, so the timer thread never runs. That is consistent with a watchdog
  thread also failing to fire (see the next point), but it is not proven. Without the hard stop, these runs would have had no budget at all.
- **An orphaned solver.** The owner paused the session during C1. I killed the runner, but its solver child
  was left running (about 685 s of CPU) and was only found and killed at the start of the rerun, about
  1–2 minutes after the rerun's C1 had started. Its result was never read. I had told the owner that no
  processes were left; **that was wrong.** Fix: each child now starts a separate watchdog process that kills
  it 5 s after its deadline (a watchdog thread does not run while the solver holds the GIL). Tested by
  starting a child with no parent supervision (`test_orphaned_child_exits_by_itself`).

Regenerate: `python scripts/run_sat_targets.py B C D` (about 100 min).

## What worked, what didn't

- **Worked:** structure. The one-starter cyclic search reproduced three unpublished table entries exactly
  and found the CA(63; 3, 21, 3) candidate, with exhaustive (definitive) answers per size. Each n took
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

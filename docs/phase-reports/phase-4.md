# Phase 4: Extend — ingredient arrays for the CK-doubling targets

Date: 2026-10-25 · Status: **draft; SAT targets B–D running**

Plan (written before any search): `docs/phase-4/plan.md`. Every run: `docs/phase-4/runs.csv`.
Direction (set by the owner): build ingredient arrays as good as or better than those behind the tier-A
Chateauneuf–Kreher doubling targets, CAN(3, 2k, v) ≤ CAN(3, k, v) + (v − 1)·CAN(2, k, v).

## Summary

- **Target A** (exhaustive one-starter cyclic search, t = 3, v = 3): complete for every n it planned.
  - Reproduced the table's unpublished "Cover starter (Colbourn, Torres-Jimenez)" sizes CA(45; 3, 14, 3) and
    CA(51; 3, 16, 3), and "Cyclic (Colbourn)" CA(66; 3, 22, 3).
  - Found **CA(63; 3, 21, 3)**, 3 rows below the snapshot and Smolen's table (66). Saved as a **candidate
    improvement, novelty check incomplete** (`docs/results/CA63_3_21_3.md`). No downstream table entry improves.
- **Targets B–D** (SAT for the strength-2 ingredients): see below.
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

(to be filled in when the runs finish)

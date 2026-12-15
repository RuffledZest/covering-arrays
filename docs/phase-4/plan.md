# Phase 4 plan: ingredient arrays for the doubling targets

*Written 2026-10-25, before any search was run. Direction set by the owner: build ingredient arrays as good
as or better than those behind the tier-A doubling targets. Use SAT or exact search for small sizes and
structured search for larger ones.*

Approved tooling: `python-sat` installed in the project venv (version 1.9.dev17, the version pip resolved
for Python 3.13 on Windows). OR-Tools has not been installed. Search kernels in C are built with the existing WSL gcc.

**Rule:** any result that would beat a table entry stops the phase immediately (human gate). The full
docs/METHOD.md §5 novelty check comes first: Nov 2024 snapshot, Smolen's current table, quick arXiv/GitHub
search.

## The targets and what they need

From `docs/phase-4/notes.md`. CK doubling: CAN(3, 2k, v) ≤ CAN(3, k, v) + (v − 1)·CAN(2, k, v).

| target (table) | strength-3 ingredient (table source) | strength-2 ingredient (table source) |
| --- | --- | --- |
| CAN(3, 28, 3) ≤ 75 | CA(45; 3, 14, 3) (cover starter, Colbourn & Torres-Jimenez) | CA(15; 2, 14, 3) (Nurmela tabu) |
| CAN(3, 32, 3) ≤ 81 | CA(51; 3, 16, 3) (cover starter) | CA(15; 2, 16, 3) |
| CAN(3, 34, 3) ≤ 88 | CA(58; 3, 17, 3) (Torres Jimenez) | CA(15; 2, 17, 3) |
| CAN(3, 40, 3) ≤ 89 | CA(59; 3, 20, 3) (SA, AG-TJ-H) | CA(15; 2, 20, 3) |
| CAN(3, 12, 6) ≤ 463 | CA(258; 3, 6, 6) (cross-sum, CKRS) | CA(41; 2, 6, 6) (Nurmela tabu) |
| CAN(3, 20, 6) ≤ 620 | CA(380; 3, 10, 6) (Torres Jimenez) | CA(48; 2, 10, 6) (SA, Torres-Jimenez) |

"Match" means building an ingredient of the table's size, which lets us rebuild the doubled record. "Improve"
means one row fewer, which would improve the doubled entry and is a human gate.

## Targets, method, budget (in run order)

| id | target | why | method | budget |
| --- | --- | --- | --- | --- |
| A | Strength-3, v = 3, one cyclic starter: (A) Z_k, N = 3k + 3; (B) Z_{k−1} + ∞, N = 3k; k = 10 … 20 | Both "cover starter" sizes fit N = 3k + 3 exactly (45 = 3·14 + 3, 51 = 3·16 + 3). This structure is small enough to search **exhaustively**, giving a definitive answer per k. B at k = 15, 17 would give 45, 51 against the table's 51, 58. | Exhaustive C search over starters x ∈ Z₃^n, using the exact difference condition below (n = k or k − 1) | 30 min total |
| B | CA(15; 2, 20, 3) (match) and CA(14; 2, 11, 3) (improve) | Strength-2 v = 3 ingredient. The table has 14 rows up to k = 10 and 15 rows from k = 11 to 20. A 14-row array at k = 11 would also give 14 rows for every k ≤ 11 by deleting columns, but not for k ≥ 14 (the targets). Still, it is the cheapest test of whether 15 is improvable at all. | SAT (CaDiCaL), symmetry breaking | 10 min + 20 min |
| C | CA(41; 2, 6, 6) (match), CA(40; 2, 6, 6) (improve) | v = 6 strength-2 ingredient for the k = 12 target | SAT | 15 min + 20 min |
| D | CA(48; 2, 10, 6) (match), CA(47; 2, 10, 6) (improve) | v = 6 strength-2 ingredient for the k = 20 target | SAT | 15 min + 20 min |
| E | CA(45; 3, 14, 3) (match) by direct SAT, only if A does not already give it | Strength-3 v = 3 ingredient without assuming structure | SAT | 20 min |
| F | CA(258; 3, 6, 6) / CA(380; 3, 10, 6) | v = 6 strength-3 ingredients | Direct SAT is too large (≈ 1–3 M auxiliary variables). Tried only if time remains, with a structure to be chosen and written down here first. | 30 min, optional |

Total planned search time: about 3.5 hours. Each run records target, method, budget, time used, result
(SAT / UNSAT / UNKNOWN at budget), and seed where relevant. Results go to `docs/phase-4/runs.csv`.

## Exact condition used in A (proof sketch, to be written out in the report)

Variant (A): columns are Z_k and the starter is x ∈ Z₃^k. The rows are x shifted by i (column c gets
x_{c−i}) plus s (mod 3) for all i ∈ Z_k and s ∈ Z₃, plus the 3 constant rows. The array is invariant under
column rotation and under adding a constant. So it is a CA of strength 3 iff for every 0 < a < b < k the
pairs (x_{j+a} − x_j, x_{j+b} − x_j), j ∈ Z_k, take every value of Z₃² except possibly (0, 0). The
constant rows supply the tuples (u, u, u).

Variant (B) adds a fixed column ∞ with x_∞ = 0 (WLOG, by adding a constant). Triples inside Z_n use the same
condition. Triples {p, p + a, ∞} need the pairs (x_{j+a} − x_j, −x_j) to cover Z₃² \ {(0, 0)} for every
a ≠ 0.

Symmetries used to cut the search (each maps a valid starter to a valid one): rotation of x, adding a
constant to x, negating x (the symbol permutation 1 ↔ 2), and reversing x (reflection j ↦ −j).


## Amendments (added after the runs; the text above is unchanged as written before them)

*2026-10-25, Phase 4 review gate.*
- **Target A range.** The table says k = 10 … 20, but the runs went n = 6 … 20 for both variants, so
  variant B reached k = 21 (the CA(63; 3, 21, 3) candidate). The plan should have said n ≤ 20.
- **Novelty runs added after the candidate** (owner informed at the human gate): variant B at n = 21
  (15 min), to test whether "Cyclic (Colbourn)" CAN(3, 22, 3) ≤ 66 is variant B; then variant C at n = 21 and 22
  (40 min), to test whether it is variant C. The C runs took 2427 s, **27 s over** their 40 minutes.
- **Symmetries.** "Adding a constant" is a symmetry for variants A and C only, **not for B**. For B, x₀ = 0
  is WLOG by rotation (`docs/proofs/cyclic-starter.md`). No result changes, since the search used only
  x₀ = 0.
- **Targets B–D.** Budgets are now hard stops per run and per target (`scripts/run_sat_targets.py`).

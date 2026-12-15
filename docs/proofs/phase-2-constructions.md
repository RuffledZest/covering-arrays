# Proofs for the Phase 2 constructions

These are known results. The proofs are written out so that every array we save rests on an argument
we have checked, not only on verified instances (docs/METHOD.md). The RMS column-reversal lemma (§5) was
originally only cited. It is now proved in `rms-column-reversal.md`.

Notation: GF(q) is the field of order q, t the strength, and "row x shows T on columns C" means
x restricted to C equals T.

## 1. CPHF expansion lemma (`ca/constructions/cphf.py`)

*Claim.* Let h_1, …, h_k ∈ GF(q)^t and let B be the q^t × k array B[x, j] = ⟨x, h_j⟩ (x ∈ GF(q)^t).
If the t × t matrix M_C with rows h_j (j ∈ C) is nonsingular, B shows every tuple of GF(q)^t on C.

*Proof.* Row x of B restricted to C is M_C x. If M_C is invertible, x ↦ M_C x is a bijection of
GF(q)^t, so every tuple appears (exactly once). ∎

*Consequences.*
- If every t-set C is nonsingular in some row r of an n × k CPHF, stacking the blocks B_r gives a CA.
  The row x = 0 is the zero row in every block, so keep it once: N = n(q^t − 1) + 1.
- SCPHF form: every h_j has first coordinate 1. Then x = (c, 0, …, 0) gives the constant row
  (c, …, c) in every block. Keep these q rows once: N = n(q^t − q) + q. Removing duplicate rows
  never removes a tuple.
- The converse also holds (a singular M_C misses a tuple, since its image is a proper subspace).
  `uncovered_sets` and the CA verifier must therefore agree exactly on which t-sets fail.
  `tests/test_constructions.py::test_broken_cphf_is_caught_twice` checks this.

## 2. Bush orthogonal arrays (`ca/constructions/bush.py`)

*Claim.* For 2 ≤ t ≤ q the vectors v_x = (1, x, …, x^{t−1}) (x ∈ GF(q)) and v_∞ = (0, …, 0, 1)
are t-wise linearly independent. For t = 3 and q even, adding v_N = (0, 1, 0) keeps this true.

*Proof.* t vectors v_x with distinct x form a Vandermonde matrix with determinant ∏(x_j − x_i) ≠ 0.
For t − 1 vectors v_x and v_∞, expand along v_∞: the minor is the (t−1) × (t−1) Vandermonde matrix
of the remaining x, nonzero. For t = 3, q even:
- det(v_x, v_y, v_N) = −(y² − x²) = −(y − x)² ≠ 0 in characteristic 2 (x ≠ y);
- det(v_x, v_∞, v_N) = ±1;
- det(v_x, v_y, v_∞) = ±(y − x) ≠ 0. ∎

By §1 with one CPHF row, the array is an OA(q^t; t, k, q) with k = q + 1, or q + 2 when t = 3 and q is
even. For odd q, v_x, v_{−x}, v_N are dependent (y² = x²). The test `test_hyperoval_column_only_works_for_even_q`
confirms that the extra column then breaks strength 3.

## 3. Fusion (`ca/constructions/fuse.py`)

*Claim.* From a CA(N; t, k, v) with t ≥ 2 and v ≥ 3 the procedure gives a CA(N − 2; t, k, v − 1),
where don't-cares follow the promise rule (they cover nothing).

*Procedure.* (a) Permute the symbols of each column so that row 0 shows the top symbol v−1 in every
column. This keeps the array a CA. (b) Delete row 0. Let R be the next row, and delete it too. (c) In
each column c, replace every remaining v−1 by R[c] if R[c] ≠ v−1, and by a don't-care otherwise.

*Proof.* Fix t columns C and a tuple T over {0, …, v−2}.
- If some row ρ other than row 0 and R shows T on C, it still does after (c): its entries on C are
  not v−1, so (c) leaves them alone.
- Otherwise R must show T. Row 0 cannot, since it is all v−1 and T has no v−1. Then R[c] = T[c] ≠ v−1
  for all c ∈ C. Pick any c₀ ∈ C and let T′ equal T except T′[c₀] = v−1. Some row ρ shows T′ in the
  original array. ρ ≠ row 0, because t ≥ 2 leaves at least one entry of T′ below v−1. ρ ≠ R, because
  R[c₀] = T[c₀] ≠ v−1. Step (c) turns ρ's v−1 in column c₀ into R[c₀] = T[c₀] and leaves its other
  entries on C unchanged. So ρ shows T. ∎

Repeated fusion fills the don't-cares first (with 0). Any filling keeps a promise-rule CA covering.
Reference: CKRS (2010) Lemma 3.1. The proof above is ours.

## 4. Chateauneuf–Kreher doubling (`ca/constructions/doubling.py`)

*Claim.* For D3 = CA(N; 3, k, v) and D2 = CA(M; 2, k, v) (same k, k ≥ 2), the array

    [ D3  D3 ]
    [ D2  D2 + s ]   for s = 1, …, v − 1 (mod v)

is a CA(N + (v − 1)M; 3, 2k, v).

*Proof.* Columns are (f, h) with f < k and h ∈ {0, 1}. Take three columns and a target (a, b, c).
- Distinct f₁, f₂, f₃: the top block restricted to them is D3 on three columns. ✓
- Otherwise exactly two share f, namely (f, 0) and (f, 1), and the third is (g, h) with g ≠ f.
  - If b = a, a row of D3 shows (a, c) on columns f, g. D3 covers pairs since t = 3 ≥ 2 and k ≥ 2.
    In the top block it shows (a, a, c). ✓
  - If b = a + s with s ≠ 0, use block s, which shows (D2[f], D2[f] + s, D2[g] + s·h). Choose the row
    of D2 showing (a, c − s·h) on f, g. ✓ ∎

Dropping any one shift block breaks coverage. `test_ck_doubling_needs_all_shifts` checks this.

## 5. Raaphorst–Moura–Stevens (`ca/constructions/rms.py`)

Let α be primitive in GF(q³), w = q² + q + 1, and Tr: GF(q³) → GF(q) the trace.

*Lemma A (proved).* The block M with rows β = α^i (i = 0, …, q³ − 2) plus the zero row, and
entries Tr(β α^j), covers columns j₁, j₂, j₃ iff α^{j₁}, α^{j₂}, α^{j₃} are linearly independent over
GF(q).

*Proof.* β ↦ (Tr(β α^{j₁}), Tr(β α^{j₂}), Tr(β α^{j₃})) is GF(q)-linear from GF(q³) to GF(q)³. Its
image is all of GF(q)³ iff its kernel is 0. The trace form (β, γ) ↦ Tr(βγ) is non-degenerate, so the
three functionals β ↦ Tr(β α^{j}) are linearly independent iff the α^{j} are. Independent functionals
on a 3-dimensional space give a bijection. Dependent ones give an image of dimension ≤ 2, so tuples
are missing. ∎ (This is RMS Thm 2 for m = 3.)

The column indices j ∈ {0, …, w − 1} give distinct points ⟨α^j⟩ of PG(2, q): α^w generates GF(q)*,
so α^i and α^j are proportional iff i ≡ j (mod w).

*Lemma B.* With M′ = M with its columns reversed (j ↦ w − 1 − j), every triple of columns that is
dependent in M is independent in M′.

**Status of Lemma B: proved** on 2026-10-25 (after Phase 2), in `docs/proofs/rms-column-reversal.md`.
The key step is that inversion x ↦ x⁻¹ on GF(q³)* sends collinear triples of PG(2, q) to non-collinear
ones, because GF(q³) has no elements of degree 2 over GF(q). Until then it was cited from the paper and
checked computationally for q = 2, 3, 4, 5, 7, 8, 9, 11.

Given Lemmas A and B, M on M′ plus the zero row covers every triple, so it is a CA(2q³ − 1; 3, w, q).

The same array is the expansion (§1) of the 2-row CPHF whose row-1 vector for column j is
(Tr(e₀ α^j), Tr(e₁ α^j), Tr(e₂ α^j)) in the basis e_m = x^m. Row 2 is the same list with its columns
reversed. Tests check that the two routes give the same multiset of rows.

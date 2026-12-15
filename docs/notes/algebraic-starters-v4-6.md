# Design note: algebraic starter forms for v = 4–6

*2026-10-25, Phase 5b. Design only: nothing here has been run, and no claim below is a result. Steps marked
**(unproved)** or **(to check)** need work before any search uses them.*

## Why

Phase 5a's free orbit-starter search (one or two starters, every digit a SAT unknown) settled nothing at
v = 4, 5, 6. The started encodings had 168k–5.9M clauses and none finished in 180–300 s, even the small v = 4
two-starter forms (168k–220k clauses, n = 15). 449 forms were over 6M clauses and could not be loaded. A free
starter of length n has v^n values (4^21 ≈ 4·10¹², 6^35 ≈ 1.7·10²⁷), and the encoding has one covering clause set
per orbit of t-sets under Z_n alone.

The aim here is to make the starter **depend on a few algebraic parameters** instead of n free digits. That
shrinks both sides:
- the unknowns: from n digits to a handful of choices, often small enough to enumerate exhaustively;
- the t-set orbits: if the starter is invariant under a larger group, the coverage condition needs checking on
  fewer t-set orbits (the encoding or the C kernel gets smaller by about the order of that group).

Search stays a tool for small ingredients (docs/METHOD.md §4). The forms below are all known ideas (cyclotomy,
m-sequences, multiplier groups); what is new would only be their combination with the orbit-starter form
(several orbits, fixed columns, symbol development, constant rows) at these v.

## Form A: multiplier-invariant starters (all v)

**Idea.** Let M ≤ Z_n^× be a group of multipliers. Require the starter to be *affine-invariant*:

  x(u·j) = μ_u(x(j)) + λ_u for all u ∈ M, j ∈ Z_n,

with μ_u a symbol automorphism (e.g. multiplication by a unit of Z_v, or of GF(v)) and λ_u ∈ H. With H = Z_v
the shift λ_u is absorbed by the symbol development, so the set of rows is invariant under j ↦ u·j up to
relabelling symbols by μ_u.

- **Unknowns.** The starter is fixed by its values on one representative of each M-orbit on Z_n (plus the λ_u,
  determined by a generator of M if M is cyclic). Examples of the number of M-orbits on Z_n for a suitable
  cyclic M of the largest order (other subgroups of that order give more orbits; counts include {0}): n = 21 → 5 (|M| = 6); n = 63 → 12 (|M| = 6); n = 31 → 2 (|M| = 30); n = 35 → 5 (|M| = 12);
  n = 124 → 7 (|M| = 30). So 4^21 becomes at most 4^5·(choices of λ), which is exhaustive in milliseconds.
- **Coverage condition.** Under Z_n ⋊ M, the t-set orbits shrink by up to |M|, so the per-instance check is
  about |M| times cheaper. **(unproved)** The orbit-starter coverage theorem (`docs/proofs/orbit-starter.md`)
  assumes only Z_n invariance. Extending it to Z_n ⋊ M needs a lemma that the row set is invariant under
  the multiplier action with the symbol relabelling μ_u. This should be a short argument (relabelling symbols
  in every column at once preserves coverage), but it must be written out, including how the fixed columns
  and constant rows transform.
- **Where it fits.** Cyclotomic vectors are the special case n = p prime, M = GF(p)^× (the whole
  multiplier group), μ = id, λ_u = log u mod v; restricted to the index-v subgroup they are invariant with λ = 0 (Colbourn 2010; our `ca/constructions/cyclotomy.py`). Form A keeps the multiplier
  structure but allows other M, composite n, several orbits and the Phase 5a extras.
- **Implementation cost.** Small. Add equality constraints to `ca/search/orbit_sat.py` (or enumerate the
  orbit representatives directly in C), and quotient the t-set orbits by M.

## Form B: field-element and LFSR starters (v = 4, 5; prime powers)

**Idea.** For v = q a prime power, take the starter to be a linear-recurring sequence over GF(q):
x_j = Tr(β·α^j), with α primitive in GF(q^m) and Tr the trace to GF(q). This is an m-sequence of period
q^m − 1. Shifts of it are Tr(β′·α^j), so the cyclic development is the set of all nonzero linear functionals
evaluated at the column points α^j.

- **Known facts used (to check against the sources).** Any t columns j₁ < … < j_t are covered by the
  q^m − 1 shifts plus the zero row as an orthogonal array iff α^{j₁}, …, α^{j_t} are linearly independent
  over GF(q). Raaphorst–Moura–Stevens and Shokri–Moura (JCD 2025) build strength-3 arrays from this, using
  extra rows for the dependent triples. **(to check)** I recall the outline, not the exact constructions; both
  papers must be read before Form B is coded, so we do not re-derive a known family and present it as ours.
- **Parameters.** m, the primitive polynomial (φ(q^m − 1)/m choices), a decimation d with gcd(d, q^m − 1) = 1,
  and the choice of columns: a subset of Z_{q^m − 1}, restricted to unions of cosets of a subgroup so that
  Form A's reduction applies. The search is over column-coset unions and a few extra rows, not over digits.
- **Symbol group.** For q = 4 the natural development is by GF(4)⁺ ≅ Z₂ × Z₂, **not** Z₄. Phase 5a used
  H = Z_v only. **(unproved)** The orbit-starter theorem should hold for any abelian group of order v acting
  on the symbols by translation, since Lemma 1 uses only that H is a group acting by translations; this needs
  to be checked line by line, and the encoding needs a GF(4) addition table.
- **Sizes.** q = 4: period 63 (m = 3) or 255 (m = 4). q = 5: 124 (m = 3). Caution on payoff: the Phase 1
  target list has only 2 t = 3, v = 4 entries (k = 154, 191) and 3 at v = 5 (k = 12, 155, 156); most v = 4, 5
  strength-3 records are already algebraic or CPHF-based. v = 6 has 77 targets (k = 12–20 and 172 up), so
  v = 6 is where a working form would matter most, and where Form B does not apply (6 is not a prime power).

## Form C: v = 6 via Z₂ × Z₃

Z₆ ≅ Z₂ × Z₃ (Chinese remainder theorem), so using Z₂ × Z₃ as the symbol group is **not** a new form
(already noted in Phase 5a). Writing each symbol as a pair, though, suggests restricted starters:

- **Product starters.** x_j = (y_j, z_j) with y a binary sequence and z a ternary sequence, each from an
  algebraic family (y an m-sequence over GF(2), z an m-sequence or cyclotomic vector over GF(3)), on a common
  column group, e.g. Z_{n₁} × Z_{n₂} ≅ Z_{n₁n₂} with gcd(n₁, n₂) = 1. Free product starters gain nothing
  (2^n · 3^n = 6^n); the gain comes only from both factors being algebraic, which leaves a few choices
  (polynomials, decimations, the coset alignment of the two factors).
- **Caution.** A 6-ary t-tuple is covered only when **one row** covers both its Z₂ part and its Z₃ part, so
  coverage does not factor into a binary and a ternary condition. The product of a CA(N₂; 3, k, 2) and a
  CA(N₃; 3, k, 3) gives N₂·N₃ rows (the known direct product), far above the table for v = 6. Form C is only
  worth anything if the shared column structure makes the joint condition hold with ~6·n rows.
  **(unproved)** I have no argument yet that it can; it is a hypothesis to test on small n.
- **Alternative for v = 6:** cyclotomy at p ≡ 1 (mod 6) (we reproduced types 3a and 4a at p = 103–163 in
  Phase 2), with Form A's extra freedom (M a proper subgroup of the index-6 subgroup, several orbits).

## How the forms shrink the search (rough, per form)

| form | free search | algebraic search |
| --- | --- | --- |
| A, v = 4, n = 21, one orbit | 4^21 ≈ 4.4·10¹² starters | ≤ 4^5 · 4 ≈ 4·10³ (M of order 6) |
| A, v = 6, n = 35 | 6^35 ≈ 1.7·10²⁷ | ≤ 6^5 · 6 ≈ 5·10⁴ (M of order 12) |
| B, q = 4, m = 3 | 4^63 ≈ 8·10³⁷ | 12 primitive polynomials × decimations × column-coset unions |
| B, q = 5, m = 3 | 5^124 | 20 primitive polynomials × decimations × column-coset unions |

(Counts of M-orbits computed directly; λ and μ choices bounded by v. Equivalent starters under the
normalisations are not yet divided out.)

## Order of work, if the owner approves running anything later

1. Write and check the Z_n ⋊ M coverage lemma (Form A) and the general-abelian-H version of Lemma 1, in
   `docs/proofs/`.
2. Reproduce known values first: Form A must recover the cyclotomic arrays already in `arrays/` (v = 4, 6), and
   Form B the RMS / LFSR arrays at q = 4, 5. That validates the code against independent constructions.
3. Only then: exhaustive Form A searches at v = 4, 5, 6 over n ≤ 130 with budgets set in a plan, aimed at the
   Phase 1 targets.
4. Form C last, as a small-n test of the hypothesis above.

## Open questions

- Is Form A with composite n and several orbits already covered by Colbourn's or Torres-Jimenez's cyclic
  constructions? The Nov 2024 tables label several v = 4–6 entries "Cyclic" or "Cover starter" without a
  published method; a reading pass is needed before anything is called new.
- For v = 4: do GF(4)⁺ and Z₄ developments give genuinely different arrays at the sizes of interest? They are
  non-isomorphic groups, so the forms differ, but whether that matters for N is unknown.

# Multi-starter cyclic ("orbit-starter") arrays: the exact coverage condition

*Phase 5a. Construction: `ca/constructions/orbit_starter.py`. Search: `ca/search/orbit_sat.py`. Written
2026-10-25, before any Phase 5a search was run (AI-assisted, Claude). It generalises
`docs/proofs/cyclic-starter.md`: that note's variants A, B and C are the cases s = 1, o = 1 below.*

## The form

Parameters: strength t, symbols Z_v, group order n ≥ 1, o ≥ 1 column orbits, f ≥ 0 fixed columns,
s ≥ 1 starters, a subgroup H ≤ Z_v of symbol shifts (we use H = Z_v or H = {0}), and c ∈ {0, 1}.

- **Columns:** K = (Z_n × {0, …, o − 1}) ∪ {∞_1, …, ∞_f}, so k = o n + f.
- **Column action:** g ∈ Z_n acts by g·(a, j) = (a + g, j) and g·∞_l = ∞_l.
- **Starters:** maps x_1, …, x_s : K → Z_v.
- **Developed rows:** for i ∈ {1..s}, g ∈ Z_n, h ∈ H, the row r_{i,g,h}(κ) = x_i((−g)·κ) + h.
- **Constant rows:** if c = 1, the v rows (u, u, …, u), u ∈ Z_v.
- N = s n |H| + c v.

Note: Z₂ × Z₃ ≅ Z₆ (Chinese remainder theorem), so for v = 6 the symbol group "Z₂ × Z₃" and "Z₆" are the
same group acting by translation. Only the labelling of the symbols differs, and covering is invariant
under relabelling symbols. Using Z₆ loses nothing.

## Lemma 1 (invariance)

For every g′ ∈ Z_n and h′ ∈ H, the developed rows read through κ ↦ g′·κ are again developed rows. So
are the developed rows with h′ added to every entry. Constant rows map to constant rows in both cases.

*Proof.* r_{i,g,h}(g′·κ) = x_i((−g)·(g′·κ)) + h = x_i((g′ − g)·κ) + h = r_{i, g − g′, h}(κ), since Z_n is
abelian and acts by an action. Also r_{i,g,h} + h′ = r_{i,g,h+h′}, with h + h′ ∈ H. A constant row read
through any column map is the same constant row; plus h′ it is the constant row u + h′. ∎

## Theorem

Choose one representative t-set C = {κ_1, …, κ_t} (in a fixed order) from each orbit of Z_n on t-subsets of K.
Let U = Z_v^t if c = 0, and U = Z_v^t minus the v constant tuples if c = 1. The form is a CA(N; t, k, v)
**iff** for every representative C and every u ∈ U there are i, g, h with

  x_i((−g)·κ_j) + h = u_j  for j = 1, …, t.    (★)

Moreover it is enough to check one u from each coset u + {(h, …, h) : h ∈ H}.

*Proof.* (⇒) (★) says exactly that the developed row r_{i,g,h} shows u on C. If c = 1 and u ∈ U, no
constant row shows u, so a developed row must.

(⇐) Take any t-set D ⊆ K and any tuple w ∈ Z_v^t on D. D = g′·C for a representative C and some g′, by the
choice of representatives, listing D as (g′·κ_1, …, g′·κ_t). If c = 1 and w is constant, a constant row shows
it. Otherwise w ∈ U, and (★) for (C, w) gives a developed row r showing w on C. By Lemma 1 the row
κ ↦ r((−g′)·κ) is a developed row, and on g′·κ_j it shows r(κ_j) = w_j. So it shows w on D.

For the cosets: if r_{i,g,h} shows u on C, then r_{i,g,h+h′} shows u + (h′, …, h′). And U is a union of such
cosets, since the constant tuples form one coset (or several, for a proper subgroup H). ∎

**Special case (H = Z_v).** (★) for some h holds iff the difference vector
(x_i(−g·κ_2) − x_i(−g·κ_1), …, x_i(−g·κ_t) − x_i(−g·κ_1)) equals (u_2 − u_1, …, u_t − u_1). So the condition
is: for each C, the difference vectors over all i, g cover Z_v^{t−1}, or Z_v^{t−1} \ {0} if c = 1. With
s = o = 1 this is the theorem of `docs/proofs/cyclic-starter.md`.

## Normalisations (each keeps the set of rows, so a search may impose it)

- **(N1) Rotating one starter.** Replacing x_i by x_i ∘ g₀ (g₀ ∈ Z_n acting on K) maps the rows
  r_{i,g,h} to r_{i, g − g₀, h}. That is the same set of rows. It can be done for each starter separately.
- **(N2) Shifting one starter (only if H = Z_v).** Replacing x_i by x_i + a maps r_{i,g,h} to r_{i,g,h+a}, the
  same set. So, for any one fixed column κ*, we may assume x_i(κ*) = 0 for every i. **The search uses
  only (N2), with κ* = ∞_1 if f ≥ 1 and κ* = (0, 0) otherwise.** For H = {0} it imposes nothing.

(N1) and (N2) can be combined only with care, because a rotation moves which entry sits at κ*. This is why
the one-starter kernel's "x_∞ = 0 and x_0 = 0" for variant B needed a separate argument. The SAT search does
not combine them. Swapping starters and symbol automorphisms are further symmetries; they are not used.
Not using them makes the search slower, but never wrong.

So an UNSAT answer for a form, under (N2) alone, means **no array of that form exists**, provided the
encoding below is a faithful transcription of (★) **and the SAT solver is correct**. The Phase 5a UNSAT
answers come from CaDiCaL 1.5.3 without a DRAT/LRAT proof, so they are solver answers, not checked
certificates; they were re-solved with Glucose 4 as a cross-check (`docs/phase-5a/unsat_crosscheck.csv`).

## Encoding (as implemented)

- Variables X[i, κ, a] (a ∈ Z_v), exactly one true per (i, κ). Unit clauses force x_i(κ*) = 0 under (N2).
- For each representative C and each coset representative u: one clause OR over (i, g, h) of z_{i,g,h,C,u}.
- For each such z, t binary clauses z → X[i, (−g)·κ_j, u_j − h].

A model gives starters satisfying (★) for every C and u. So by the theorem it gives a CA, and the array is
then checked by both verifiers anyway. Conversely, any starters satisfying (★) give a model: set each z to
the truth of its conjunction. So the encoding is SAT iff an array of the form (with (N2)) exists.

The encoding is validated against the independent C kernel (`ca/search/cyclic_starter.c`) on the
one-starter forms. Solution counts must agree under the same normalisation
(`tests/test_orbit_sat.py`).

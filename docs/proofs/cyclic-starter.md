# One-starter cyclic arrays: the exact strength-3 condition

*Phase 4, target A. Construction: `ca/constructions/cyclic_starter.py`. Search: `ca/search/cyclic_starter.c`.
Written 2026-10-25 (AI-assisted, Claude). This proves the condition the exhaustive search checks, so that
"no starter exists" results mean "no array of this form exists". It holds for any v; the search uses v = 3.*

## Setup

Let x = (x_0, …, x_{n−1}) ∈ Z_v^n (indices mod n). Row (i, s), for i ∈ Z_n and s ∈ Z_v, has entry
x_{c−i} + s in column c ∈ Z_n.

- **Variant C:** the v·n rows (i, s). k = n.
- **Variant A:** C plus the v constant rows (u, u, …, u). N = v n + v, k = n.
- **Variant B:** A with an extra column ∞, whose entry is s in row (i, s) and u in constant row u
  (that is, x_∞ = 0). N = v n + v, k = n + 1.

*x_∞ = 0 is no restriction.* The general form has entry x_∞ + s in column ∞. Relabelling s ↦ s − x_∞ in the
rows (i, s) turns it into the form above with starter x − x_∞ (subtract x_∞ from every entry). This only
permutes rows. So "no variant-B starter exists" means no array of the general one-starter-plus-∞ form exists.

## Lemma 1 (rotation invariance)

The map c ↦ c + 1 on the columns Z_n (fixing ∞) sends the row set to itself.

*Proof.* Row (i, s) read through the shifted columns has entry x_{(c+1)−i} + s = x_{c−(i−1)} + s in column c,
which is row (i − 1, s). Column ∞ holds s in both. Constant rows are unchanged. ∎

So a column set {c_1 < c_2 < c_3} ⊂ Z_n is covered iff {0, a, b} is, with a = c_2 − c_1 and b = c_3 − c_1,
0 < a < b < n. A set {c_1, c_2, ∞} is covered iff {0, a, ∞} is, with a = c_2 − c_1 ∈ {1, …, n − 1}.
Rotating by −c_2 instead gives {0, n − a, ∞}, the same column set. So a ≤ n/2 would suffice. The search checks
every a, which is redundant but harmless. (Consistently, E(a) ⊇ Z_v² \ {(0, 0)} iff E(n − a) does, via the
bijection (d, y) ↦ (−d, y + d), which fixes (0, 0).)

## Theorem

For 0 < a < b < n let D(a, b) = {(x_{j+a} − x_j, x_{j+b} − x_j) : j ∈ Z_n}, and for 0 < a < n let
E(a) = {(x_{j+a} − x_j, x_j) : j ∈ Z_n}.

1. Variant C is a CA(v n; 3, n, v) iff D(a, b) = Z_v² for all 0 < a < b < n.
2. Variant A is a CA(v n + v; 3, n, v) iff D(a, b) ⊇ Z_v² \ {(0, 0)} for all 0 < a < b < n.
3. Variant B is a CA(v n + v; 3, n + 1, v) iff the condition in 2 holds, **and**
   E(a) ⊇ Z_v² \ {(0, 0)} for all 0 < a < n.

*Proof.* By Lemma 1 it is enough to look at the column sets {0, a, b} and {0, a, ∞}.

*Columns {0, a, b}.* Put j = −i. Row (i, s) shows (x_j + s, x_{j+a} + s, x_{j+b} + s). Given a target
(u_1, u_2, u_3), such a row exists iff some j has (x_{j+a} − x_j, x_{j+b} − x_j) = (u_2 − u_1, u_3 − u_1).
Then s = u_1 − x_j, and s ranges over all of Z_v. As (u_1, u_2, u_3) ranges over Z_v³, the difference pair
(u_2 − u_1, u_3 − u_1) takes every value of Z_v². So the developed rows cover exactly the tuples whose
difference pair lies in D(a, b). A constant row shows (u, u, u), whose difference pair is (0, 0), and it
shows every such tuple. This gives 1 (no constant rows), and the Z_n-part of 2 and 3.

*Columns {0, a, ∞}* (variant B). Row (i, s) shows (x_j + s, x_{j+a} + s, s). Target (u_1, u_2, u_3) is shown
iff s = u_3 and some j has x_j = u_1 − u_3 and x_{j+a} − x_j = u_2 − u_1. The map
(u_1, u_2, u_3) ↦ (u_2 − u_1, u_1 − u_3) is onto Z_v² with every fibre of size v, and u_3 is then free. So
the developed rows cover exactly the tuples with (u_2 − u_1, u_1 − u_3) ∈ E(a). The constant rows cover
exactly the tuples (u, u, u), whose pair is (0, 0). ∎

**Remark.** `plan.md` and the C kernel state the ∞ condition with (x_{j+a} − x_j, −x_j). Negating the second
coordinate is a bijection of Z_v² that fixes (0, 0), so it is the same condition.

## Symmetries used in the search

Each map below sends a starter satisfying the condition to another one, so the search may fix x_0 = 0 and
skip equivalent starters:
- **rotation** x_j ↦ x_{j+1}: the same row set (Lemma 1);
- **adding a constant** x_j ↦ x_j + c (variants A and C only): all differences are unchanged, so D(a, b)
  is unchanged. In variant B it is **not** a symmetry, because E(a) uses x_j itself: its second coordinates
  shift by c. **For B, x_0 = 0 is reached by rotation instead.** A valid B starter must contain a 0, since
  E(a) has to contain a pair (d, 0) with d ≠ 0; rotate that 0 to position 0.
- **negation** x ↦ −x: D and E are negated, and −(Z_v² \ {(0, 0)}) is the same set;
- **reversal** x_j ↦ x_{−j}: D(a, b) for the reversed starter is D(a, b) of the original read at the
  reflected columns (j ↦ −j sends {0, a, b} to {0, −a, −b}, again a valid set of differences), and E(a)
  becomes E(−a), which is also checked.

The kernel uses only the x_0 = 0 normalisation for its counts ("32 starters with x_0 = 0" and so on). The
other symmetries are not used to prune, so the reported "none (exhaustive)" results do not depend on them.

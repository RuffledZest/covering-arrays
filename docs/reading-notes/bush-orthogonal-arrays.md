# Bush orthogonal arrays

**Source.** K. A. Bush, *Orthogonal arrays of index unity*, Ann. Math. Statist. 23 (1952) 426–434.
Also Hedayat–Sloane–Stufken (1999) Thm 3.1, and Grömping (2026) Secs. 3.2 and 3.4.2 (permutation-vector view).

**What it gives.** OA(q^t; t, q + 1, q) for a prime power q and t ≤ q, and OA(q³; 3, q + 2, q) for
even q. An OA of index 1 has N = v^t, which meets the lower bound, so these are optimal: CAN = q^t at
these k.

**How.** Rows are the polynomials of degree < t over GF(q). Columns evaluate the polynomial at each field
element, plus a column for the leading coefficient ("point at infinity"). For t = 3 and even q there is
an extra column for the x-coefficient (hyperoval nucleus). Proof in `docs/proofs/phase-2-constructions.md` §2.

**Implementation.** `ca/constructions/bush.py` (direct). The same array is a 1-row CPHF
(`ca/constructions/cphf.bush_cphf`), and the tests check that the two routes agree.

**Table rows reproduced (exact N and k):** t = 2: q = 3, 4, 5, 7, 8, 9; t = 3: q = 3, 4, 5, 7, 8, 9;
t = 4: q = 4, 5, 7, 8; t = 5: q = 5. That is 17 rows. Four of them carry another label in the table
(t = 2, v = 4 and 8 are "Derive from strength 3", t = 4, v = 4 is "Derive from strength 5"), but N
and k are identical.

**Gotchas.**
- t ≤ q is required. For t > q (e.g. t = 4, v = 3) the table's N = v^t rows come from other
  constructions (derived from higher strength), not Bush.
- The hyperoval column only works for even q (tested).
- v = 6 has no OA of strength 2 with more than 3 columns (no pair of orthogonal Latin squares of
  order 6), which is why CAN(t, k, 6) rises above 6^t quickly.

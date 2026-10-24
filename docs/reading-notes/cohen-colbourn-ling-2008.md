# Cohen, Colbourn, Ling (2008): what the "Cohen-Colbourn-Ling" table label means

*Time-boxed reading, 2026-10-24. Outcome: family **hybrid**, confidence **probable**.*

M. B. Cohen, C. J. Colbourn, A. C. H. Ling, *Constructing strength three covering arrays with augmented
annealing*, Discrete Mathematics 308 (2008) 2709–2722. Conference precursor: *Augmenting simulated
annealing to build interaction test suites*, ISSRE 2003.

## What was tried

| Source | Result |
| --- | --- |
| The 2008 paper (Elsevier) | No open copy found. |
| M. B. Cohen, PhD thesis, Auckland 2004 (*Designing test suites for software interaction testing*) | Full text restricted to University of Auckland members (DSpace record 2292/1268). |
| Colbourn, CA06 lecture slides (uottawa) | One line: "Cohen/C/Ling (2004) to t=3, adjoining more than two copies, all g" under *Generalizing Roux*. |
| Colbourn, Martirosyan, Tran Van Trung, Walker (2006), *Roux-type constructions for covering arrays of strengths three and four*, DCC 41 (open preprint) | States CCL's theorem and uses CCL as a table authority. Main source below. |
| Grömping (2026) report, Secs. 3.8 and 7.8.3 | Describes Theorem 3, and says CCL's DCAs came from simulated annealing and are unavailable. |

## What the construction is

CMTW (2006), Theorem 3.3, citing CCL:

> CAN(3, kℓ, v) ≤ CAN(3, k, v) + CAN(3, ℓ, v) + CAN(2, ℓ, v) · DCAN(2, k, v)

Grömping's Sec. 7.8.3 gives the array form. Take A = CA(N; 3, ℓ, v), B = CA(M; 2, k, v),
C = CA(Q; 2, ℓ, v), and a difference covering array D = DCA(R; 2, k, v). Stack:

- E1 = k side-by-side copies of A;
- E2 = B with every column repeated ℓ times;
- E3 = (R × k blocks of C) + (D with each entry expanded to a Q × ℓ block), mod v.

A DCA(R; 2, k, v) is an R × k array over Z_v in which, for every pair of columns, the differences of the
two columns take every non-zero value. The multiplication table of GF(q) without its zero row is a
DCA(q − 1; 2, q, q). CCL's Table 13 lists smaller DCAs found **by simulated annealing** for
v = 3..10 and k = 2..10. The arrays themselves were not published.

**A likely typo in the report.** Grömping writes B = CA(M; 2, k, v), but E2 = B ⊗ 1_ℓ is the only
block that can cover a triple of columns with the same ℓ-index and three different k-indices. That
needs B to have **strength 3**, as in CMTW's CAN(3, k, v) term. I follow CMTW. The numeric check below
uses CMTW's form. Flagged for the reading of the paper, if we ever get it.

## Evidence that the table label is this construction

1. CMTW (2006), Sec. 5, built the tables that became the Colbourn tables. Its legend lists
   "ℓ Roux-type [10]", with [10] = CCL, and uses ℓ for many strength-3 entries.
2. A numeric check (`ca.records` values as ingredients, DCAN left free in [v−1, 3v]) matches the
   CMTW form for 52 of the 75 CCL entries in t = 3, v = 3–6 (v = 3: 15/16, v = 4: 2/2, v = 5: 0/1,
   v = 6: 35/56). A free DCAN makes this check permissive, so it is supporting evidence only.
   Misses are expected because ingredient records improved after 2008. Re-run with
   `python scripts/phase2_fits.py` (section 3 of `docs/phase-2/fits.md`).

## Why "hybrid" and why only "probable"

The record-setting step is a recursion, but it depends on DCAs that only annealing produced. If the label
instead means "augmented annealing" in the paper-title sense (annealing seeded by an algebraic
construction), it is still construction plus annealing. **Both readings give hybrid**, which is the
condition for "probable". It is not "stated" because nothing we read says in so many words that the 2024
tables' "Cohen-Colbourn-Ling" label is Theorem 3.3.

## Consequences

- The 75 entries move from `unclassified` to `hybrid` / `probable`. They are in target tier B, never tier A.
- To reproduce any of them we would need DCAs. Small DCAs are a natural thing for our own search tools to find
  (Phase 4, exploration allowed for small ingredients). For prime-power v the GF(v) multiplication
  table gives DCAN(2, k, v) ≤ v − 1 for k ≤ v.

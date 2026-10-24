# Cyclotomy (Colbourn 2010)

**Source.** C. J. Colbourn, *Covering arrays from cyclotomy*, Des. Codes Cryptogr. 55 (2010) 201–219,
Constructions 4.1–4.4. The paper itself was not read. The construction follows Grömping (2026) Sec. 6.1,
whose worked example (q = 5, v = 4 gives the vector 00132) our code reproduces.

**What it gives.** For a prime power q ≡ 1 (mod v): a q × q circulant-like matrix A from the discrete
logarithms mod v. A small menu of variants (types) adds constant rows or a zero column, or "develops"
A mod v (stacking A, A+1, …, A+v−1). Which q reaches which strength is **not a theorem**: Colbourn
checked each q by computer, and Grömping found mistakes in the paper's tables. So every array is
certified only by verification, and we make no general claim.

**Implementation.** `ca/constructions/cyclotomy.py`, prime q only (types 1, 2, 3, 3a, 4, 4a). Prime
powers would need the field version of A. Our `ca.gf` supports that, but it isn't needed for the rows
below.

**Matching table rows to types.** For every "Cyclotomy (Colbourn)" row with t = 3–4, v = 3–6 and
N ≤ 3000 (50 rows), `scripts/phase2_fits.py` finds exactly one (type, prime q) whose (N, k) formula fits
(listed in `docs/phase-2/fits.md`). Rows reproduced exactly
and verified (ours numpy, ours C, ca-tools C):

| t | v | k | N | q | type |
| --- | --- | ---: | ---: | ---: | --- |
| 3 | 4 | 38 | 152 | 37 | 4a |
| 3 | 4 | 54 | 212 | 53 | 3a |
| 3 | 6 | 104 | 624 | 103 | 4a |
| 3 | 6 | 152 | 906 | 151 | 3a |
| 3 | 6 | 164 | 978 | 163 | 3a |

The t = 4 rows (v = 3: N = 669 and up, k ≥ 224) were not built. Verifying them needs C(224, 4) ≈ 10⁸
column sets × ~700 rows, which takes too long on this machine for a quick check.

## Finding: the table's CAN(3, 128, 6) ≤ 762 is not supported

The only type that fits (N, k) = (762, 128) is q = 127, type 3a. Built as described, it **fails**
(5334 column sets with gaps). Even type 3, without the extra column, fails with the same gaps. So the
developed cyclotomic matrix for q = 127, v = 6 is not strength 3. Type 4a with q = 127 **does** verify,
giving CA(768; 3, 128, 6). That is 6 rows more than the table.

**This was already found and published by Smolen**, so our result is an independent confirmation, not
a discovery. ca-tools commit 563a2b4 (2026-10-24) marks the entry DISPUTED: "Colbourn (2010) type 3a
fails at q = 127, 2161, 2311 (property 4a holds)". It also enters a verified type-4a CA(768; 3, 128, 6),
the same size as ours. The README's living-table notes say the same. Possible caveats about the original
table entry:
- another construction might reach 762, although the label says cyclotomy;
- the paper might use a variant that differs from Grömping's description (we have not read it).

Consequence for us: for 105 ≤ k ≤ 128, treat the certified bound as 768, not 762, until a 762-row
array is seen. Smolen's current table already does this. Recorded in the Phase 2 report.

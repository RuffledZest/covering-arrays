# Covering perfect hash families (CPHFs)

**Sources.** Sherwood, Martirosyan, Colbourn (2006), *Covering arrays of higher strength from
permutation vectors*, J. Combin. Des. 14, 202–213 (SCPHF form). Wagner, Colbourn, Simos (2022), *IPO
strategies for covering perfect hash families*, AMC (CPHF form). Colbourn, Lanus, Sarkar (2018), DCC 86
(random extension and conditional expectation). Grömping (2026) Secs. 3.4, 3.7 and 6.6.

**What it is.** An n × k array of vectors over GF(q). A set of t columns is covered by a row if the
t × t matrix of that row's vectors is nonsingular, and the CPHF condition is that every t-set is
covered by some row. Each row expands to a q^t-row block. Stack the blocks and drop repeated rows:
- CPHF form: N = n(q^t − 1) + 1;
- SCPHF form (first coordinate fixed to 1): N = n(q^t − q) + q.

Proof in `docs/proofs/phase-2-constructions.md` §1.

The appeal: the covering check needs only C(k, t) small determinants instead of scanning q^t-row blocks,
and the object is tiny (n × k vectors), so it suits search for large k. Most t = 3–4, v = 4–5 records
are CPHFs found by search (2018–2022).

**Field instance matters for imported CPHFs.** A CPHF from a paper only works with the GF(q) it was
built in (Grömping Sec. 3.7: GF(8) and GF(9) instances differ between SMC, Walker–Colbourn and the
R package `lhs`). Our fields are fixed by `ca.gf.find_modulus` (smallest primitive polynomial). Any
imported CPHF must be converted or rebuilt in our instance. The ones we construct are self-consistent.

**Implementation.** `ca/constructions/cphf.py`: `expand` (both forms), `uncovered_sets` (independent
determinant check, Leibniz formula over GF(q)), `bush_cphf` (1 row) and `rms_cphf` (2 rows).

**Reproduced via the CPHF route (exact table rows):** RMS as a 2-row CPHF for q = 4, 5, 7, i.e.
CA(127; 3, 21, 4), CA(249; 3, 31, 5), CA(685; 3, 57, 7). Bush as a 1-row CPHF is covered by tests.

**Search for slice entries (exploration): none found.** The bounded simulated-annealing search
(`ca/search/cphf_search.py`, 2 seeds × 10 min) tried five 2-row targets in t = 3–4, v = 3–5. The best
it reached was 2 uncovered triples for CAN(3, 24, 5) = 245 and 47 uncovered 4-sets for
CAN(4, 20, 5) = 1249. Log: `docs/phase-2/cphf_search_log.csv`.

**Side finding.** For t = 3, the affine plane AG(2, q) is GF(q²). Taking row 1 = ω^j and
row 2 = ω^{mj} over the q² − 1 nonzero elements gives a valid 2-row SCPHF for q = 3 (m = 5 or 7): a
CA(51; 3, 8, 3). It fails for q = 4, 5, 7, 8: at best 5, 24, 160 and 315 triples stay uncovered. So the
SMC CA(245; 3, 24, 5) is not a power map, and the affine analogue of the RMS reversal does not carry over.

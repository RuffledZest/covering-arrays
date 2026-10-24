# Raaphorst–Moura–Stevens (2014): strength 3 from LFSR sequences

**Source.** S. Raaphorst, L. Moura, B. Stevens, *A construction for strength-3 covering arrays from
linear feedback shift register sequences*, Des. Codes Cryptogr. 73 (2014) 949–968. The paper itself was
not obtained (paywalled; Moura's 2013 RICAM slides return HTTP 403). The construction was taken from
the restatement in Tzanakis, Moura, Panario, Stevens (manuscript on Moura's Ottawa page), Sec. 2,
including their citation of RMS Thm 2.

**What it gives.** CA(2q³ − 1; 3, q² + q + 1, q) for every prime power q. It is the table record for
q = 4, 5, 7, 8, 9, 11, 13, 16, 17, 19, …; for q = 3, 45 < 53, so not there.

**How.** Take the m-sequence a_i = Tr(α^i), with α primitive in GF(q³). Stack:
- the q³ − 1 cyclic shifts of its first w = q² + q + 1 terms;
- the same with the columns reversed;
- one zero row.

Columns are the points of PG(2, q). One block covers exactly the non-collinear triples, and the
reversal sends every collinear triple to a non-collinear one. Both steps are now proved
(`docs/proofs/rms-column-reversal.md`). The reversal works because it amounts to inversion x ↦ x⁻¹ on
GF(q³)*, and any multiplier λ α^{−j} would do. For odd q, squaring works too.

**Implementation.** `ca/constructions/rms.py` (direct, via the trace in our own GF(q³) built over
GF(q)) and `ca/constructions/cphf.rms_cphf` (as a 2-row CPHF). The tests check that both routes give
the same rows. Any primitive α works (the proof uses nothing else about α). We have not shown that different α
give equivalent arrays. We use the smallest
primitive element of our fixed field instance.

**Table rows reproduced (exact):** q = 4 (127, k = 21), 5 (249, 31), 7 (685, 57), 8 (1023, 73),
9 (1457, 91) and 11 (2661, 133), plus the fused rows v = 8 (1455, 91) and v = 10 (2659, 133).

**Relevance.** Viewing the RMS array as a 2-row CPHF over PG(2, q) is the natural way to extend it
(extra CPHF rows give extra column blocks). Lemma B is proved in `docs/proofs/rms-column-reversal.md`.

**Cost note.** Building GF(q³) with our table-based field takes ~2 s for q = 9, 9 s for q = 11 and
29 s for q = 13. Verifying the q = 11 array (2661 × 133) takes ~45 s with numpy.

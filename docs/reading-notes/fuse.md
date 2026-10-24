# Symbol fusion

**Source.** Colbourn, Kéri, Rivas Soriano, Schlage-Puchta (2010), *Covering and radius-covering arrays:
constructions and classification*, Discrete Appl. Math. 158, Lemma 3.1 (in its proof). Described in
Grömping (2026) Sec. 5.1.

**What it gives.** CAN(t, k, v − 1) ≤ CAN(t, k, v) − 2 for t ≥ 2. Repeating it f times gives
v − f symbols and N − 2f rows. For t = 2 and the Bose OA, Colbourn (2008) Lemma 3.2 removes 3 rows
once ("fuseBose"). We did not implement that variant.

**How.** Make row 0 all top symbol and drop it. Use the next row R to "absorb" the top symbol: every
top symbol in column c becomes R[c], or a don't-care if R[c] is itself top. Drop R. Proof (ours, for
general t) in `docs/proofs/phase-2-constructions.md` §3.

**Implementation.** `ca/constructions/fuse.py`. Don't-cares are kept as `*` in saved files (promise
rule) and filled with 0 before a further fusion.

**Table rows reproduced (exact):** RMS q = 9 fused → CA(1455; 3, 91, 8), and RMS q = 11 fused →
CA(2659; 3, 133, 10). Both are labelled "Raaphorst-Moura-Stevens fuse" in the table.

**v = 7 → v = 6 (owner's request).** Built and verified:

| array | ours | v = 6 record | gap |
| --- | ---: | ---: | ---: |
| Bush OA(49; 2, 8, 7) fused | CA(47; 2, 8, 6) | 42 | +5 |
| Bush OA(343; 3, 8, 7) fused | CA(341; 3, 8, 6) | 301 | +40 |
| Bush OA(2401; 4, 8, 7) fused | CA(2399; 4, 8, 6) | 1975 | +424 |
| CK-doubled CA(637; 3, 16, 7) fused | CA(635; 3, 16, 6) | 510 | +125 |
| RMS CA(685; 3, 57, 7) fused | CA(683; 3, 57, 6) | 624 | +59 |
| Bush OA(512; 3, 10, 8) fused twice | CA(508; 3, 10, 6) | 380 | +128 |
| Bush OA(4096; 4, 9, 8) fused twice | CA(4092; 4, 9, 6) | 2768 | +1324 |
| RMS CA(1023; 3, 73, 8) fused twice | CA(1019; 3, 73, 6) | 624 | +395 |

Table-wide check (`scripts/fuse_analysis.py`, `docs/phase-2/fuse_v6.csv`): for t = 3 and t = 4 and
every k, best(t, k, 6 + f) − 2f never beats best(t, k, 6) for f = 1, 2, 3. The only ties (22, all
t = 4) are v = 6 records that **are** fused v = 7 records ("… fuse" labels). For t = 3 the closest a
fused v = 7 record gets is 40 rows worse. **Conclusion: fusion from higher v offers nothing new for our
v = 6 slices; the tables already use it.**

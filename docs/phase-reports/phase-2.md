# Phase 2: Reproduce known records

Date: 2026-10-24 · Status: **done, awaiting owner review**

## Summary

- **35 table rows reproduced exactly** (same N and same k as a snapshot row), every one built by our own
  code and passing all three verifiers: ours (numpy), ours (C) and ca-tools `ca_verify.c`. Each has a
  provenance sidecar in `arrays/`. That covers 17 Bush OAs, 5 Chateauneuf–Kreher doublings, 6 RMS arrays,
  2 fused RMS arrays and 5 cyclotomic arrays. Three of the RMS rows were also built a second way, as CPHF
  expansions.
- **Cyclotomy: the table's CAN(3, 128, 6) ≤ 762 is not supported.** The only matching (q, type) is
  q = 127, type 3a, and it fails verification (5334 column sets with gaps). Type 4a with q = 127 gives a
  verified CA(768; 3, 128, 6). **Smolen found this first:** ca-tools commit 563a2b4 (2026-10-24) already
  marks the entry DISPUTED and holds a verified 768-row array. Ours is an independent confirmation.
- **Fusion v = 7 → 6 (owner's request): a clean negative result.** All 8 fused arrays verify, but each
  is 5–1324 rows worse than the current v = 6 record. Table-wide, fusing any v = 7, 8 or 9 record never
  beats a t = 3–4, v = 6 record. The only ties are v = 6 records that are themselves fused v = 7 records.
- **CPHF:** a general CPHF/SCPHF expansion with an independent determinant check. It reproduces RMS
  and Bush. A bounded annealing search for five 2-row (S)CPHFs that would reproduce slice entries
  **found none** (closest: 2 uncovered triples for CAN(3, 24, 5) = 245).
- **Before Phase 2:** Cohen–Colbourn–Ling settled as `hybrid` / `probable` (time-boxed). The tier rule
  was changed so "probable" alone never reaches tier A. Tier A is now 69 rows, all `stated`.
- **Found a false-positive bug in ca-tools' `ca_verify.py`** (out-of-range symbols can stand in for a
  missing tuple). It is written up with reproducers in `docs/upstream-notes/ca-tools.md`, together with the
  1-based shift difference. Nobody has been contacted.
- 232 tests passed locally at the review gate (Windows, Python 3.13). CI not run. (An earlier draft said
  217; tests were added afterwards.)

## Pre-Phase-2 items

**1. Cohen–Colbourn–Ling (2008), time-boxed.** The paper and Cohen's thesis are not openly available (the thesis is
restricted to Auckland). CMTW (2006), the precursor of the Colbourn tables, labels the same authority
"Roux-type [10]" = CCL and states CCL's Theorem 3.3:
CAN(3, kℓ, v) ≤ CAN(3, k, v) + CAN(3, ℓ, v) + CAN(2, ℓ, v)·DCAN(2, k, v).
Grömping's report says CCL's DCA ingredients came from simulated annealing and were never published.
A numeric check fits 52 of the 75 entries using table ingredients. It is permissive, because the DCA
size is free. Both readings of the label (recursion with annealed DCAs, or annealing seeded by
algebra) are construction plus annealing, so the family is **hybrid**, with confidence **probable**. Details:
`docs/reading-notes/cohen-colbourn-ling-2008.md`. I also flagged an apparent typo in the report
(strength 2 vs 3 for one ingredient).

**2. Tier rule.** Tier A now requires family greedy/recursive, confidence **stated** and year < 2015.
Everything else in greedy/recursive/hybrid is tier B. Result: tier A 69 (all recursive, stated),
tier B 192, including all 45 density-based "probable" rows and the 75 CCL rows. There is a test asserting that
no non-"stated" label reaches tier A. `docs/phase-1/targets.md` was updated to match.

## What was built

New code: `ca/gf/` (finite fields), `ca/constructions/{bush, fuse, doubling, rms, cphf}.py`,
`ca/provenance.py`, `ca/search/cphf_search.py`, plus scripts `reproduce_phase2.py`, `fuse_analysis.py`
and `search_cphf.py`.

**GF(q).** Our own table-based fields. Any field can be built as an extension of a smaller one, which
the RMS trace map GF(q³) → GF(q) needs. The modulus is fixed (the smallest primitive polynomial), so instances
are reproducible. Tests check every field axiom **exhaustively** on 27 fields: GF(q) for
q ∈ {2, 3, 4, 5, 7, 8, 9, 11, 13, 16, 17, 19, 23, 25, 27, 29, 31, 32, 49, 64}, plus the extensions
GF(2³), GF(3³), GF(4³), GF(5³), GF(2²), GF(3²) and GF(4²) built over their base fields. They also check
subfield embedding, Frobenius and generator order. The larger extensions used for records (GF(q³) for
q = 7, 8, 9) are checked by **random sampling** of the axioms, since exhaustive associativity there
needs 10⁸–10⁹ lookups. GF(11³) is not axiom-tested; arrays built on it are verified. The `galois`
package was not needed.

**Provenance.** `ca.provenance.save` writes `arrays/<name>.txt` and a `.json` sidecar with t, k, v, N,
construction, parameters, references, git commit and dirty flag, seed, date, sha256, each verifier's
exit code (and which ca-tools build ran), and the snapshot comparison. An array counts as verified only if
every verifier exits 0. Arrays over 5 MB go to `arrays/large/` (ignored by git). None reached that size.

Regenerate everything with one command:

```
python scripts/reproduce_phase2.py
```

## Reproductions (all verified by ours-numpy, ours-C and ca-tools C)

| construction | table rows matched exactly |
| --- | --- |
| Bush OA | t=2: v=3,4,5,7,8,9 · t=3: v=3,4,5,7,8,9 · t=4: v=4,5,7,8 · t=5: v=5 (17) |
| CK doubling (Bush ingredients) | CAN(3,12,5)=225 ✓slice, (3,16,7)=637, (3,18,8)=960, (3,20,9)=1377, (3,24,11)=2541 (5) |
| RMS | CAN(3,21,4)=127 ✓slice, (3,31,5)=249 ✓slice, (3,57,7)=685, (3,73,8)=1023, (3,91,9)=1457, (3,133,11)=2661 (6) |
| RMS + fuse | CAN(3,91,8)=1455, CAN(3,133,10)=2659 (2) |
| Cyclotomy (prime q; added after first review) | CAN(3,38,4)=152 ✓slice, (3,54,4)=212 ✓slice, (3,104,6)=624 ✓slice, (3,152,6)=906 ✓slice, (3,164,6)=978 ✓slice (5) |
| CPHF expansion (RMS as 2-row CPHF) | same rows as RMS for q = 4, 5, 7 (3, not counted again) |

Also built, but not records: RMS q = 3 (53 vs 45), cyclotomy q = 127 type 4a (768 vs the table's 762,
see below), and the eight v = 6 fusions below.

### Cyclotomy

Prime-q types 1–4a, following Grömping Sec. 6.1 (`ca/constructions/cyclotomy.py`, note in
`docs/reading-notes/cyclotomy.md`). For each small "Cyclotomy (Colbourn)" row in t = 3–4, v = 3–6, a script
found the unique (type, q) fitting (N, k). All five t = 3 rows we built verify. The q = 127, v = 6 row does
not: type 3a (the table's 762) has 5334 column sets with gaps, while type 4a (768) verifies. Caveats:
another construction might reach 762, and we have not read Colbourn (2010) itself. Smolen's ca-tools
commit 563a2b4 had already disputed this entry, plus q = 2161 and 2311, and entered a verified 768. We
noticed this only later, after writing the paragraph above. The t = 4 cyclotomy rows (k ≥ 224) were
not built: verifying C(224, 4) ≈ 10⁸ column sets is too slow for a quick check.
Full list: `docs/phase-2/reproductions.csv`.

### Fusion to v = 6

| ingredient | result | v = 6 record | gap |
| --- | --- | ---: | ---: |
| Bush OA(49; 2, 8, 7) | CA(47; 2, 8, 6) | 42 | +5 |
| Bush OA(343; 3, 8, 7) | CA(341; 3, 8, 6) | 301 | +40 |
| Bush OA(2401; 4, 8, 7) | CA(2399; 4, 8, 6) | 1975 | +424 |
| CK doubling CA(637; 3, 16, 7) | CA(635; 3, 16, 6) | 510 | +125 |
| RMS CA(685; 3, 57, 7) | CA(683; 3, 57, 6) | 624 | +59 |
| Bush OA(512; 3, 10, 8), twice | CA(508; 3, 10, 6) | 380 | +128 |
| Bush OA(4096; 4, 9, 8), twice | CA(4092; 4, 9, 6) | 2768 | +1324 |
| RMS CA(1023; 3, 73, 8), twice | CA(1019; 3, 73, 6) | 624 | +395 |

Table-wide (`scripts/fuse_analysis.py`): best(t, k, 6+f) − 2f ≥ best(t, k, 6) for every k, f = 1–3,
t = 3–4. For t = 3 the closest is +40 (k = 8). For t = 4 there are 22 ties, all v = 6 entries already labelled
"… fuse" of the v = 7 entry. **Fusion is already fully exploited in these slices.**

### CPHF

`ca/constructions/cphf.py` expands CPHFs (N = n(q^t−1)+1) and SCPHFs (N = n(q^t−q)+q) and checks
them independently by determinants. RMS as a 2-row CPHF reproduces the q = 4, 5, 7 rows, with the same
rows as the direct trace construction. Bush is a 1-row CPHF (tested).

**Search for slice entries that need only a 2-row (S)CPHF.** This was simulated annealing,
`ca/search/cphf_search.py`, with distinct vectors per row, 2 seeds and 10 minutes per seed. Full log:
`docs/phase-2/cphf_search_log.csv`.

| target (table row) | form | best uncovered t-sets | found |
| --- | --- | ---: | --- |
| CAN(3, 24, 5) ≤ 245 (SMC 2006) | SCPHF | 2 | no |
| CAN(4, 11, 3) ≤ 159 (TJ-IM) | SCPHF | 3 | no |
| CAN(4, 17, 4) ≤ 508 (IM-TJ-AJ-AG) | SCPHF | 34 | no |
| CAN(4, 16, 5) ≤ 1245 (TJ-IM) | SCPHF | 4 | no |
| CAN(4, 20, 5) ≤ 1249 (TJ-IM) | CPHF | 47 | no |

A structured attempt for t = 3 (affine plane as GF(q²), second row a power map) works only for
q = 3. For q = 5 at least 24 triples stay uncovered. These records came from dedicated searches (SMC's,
and Torres-Jimenez's 3-stage method). A generic annealer with a 10-minute budget does not match them,
which fits docs/METHOD.md lesson 1. No arrays from search were saved.

## Proofs and notes

- `docs/proofs/phase-2-constructions.md`: proofs for the CPHF expansion lemma, Bush (including the
  even-q hyperoval column), fusion (our own proof for general t ≥ 2), CK doubling, and RMS Lemma A.
  RMS Lemma B (column reversal fixes every collinear triple) is now **proved** in
  `docs/proofs/rms-column-reversal.md` (written right after Phase 2).
- Reading notes in `docs/reading-notes/`: one each for Bush, fuse, CK doubling, RMS, CPHF, cyclotomy and CCL.
- Phase 4 lead recorded in `docs/phase-4/notes.md`: the top doubling targets depend on unpublished small
  ingredient arrays. Building better ones (SAT or exact search where sizes allow) is a candidate direction.

## ca-tools discrepancies (for possible upstream reporting; not sent)

`docs/upstream-notes/ca-tools.md` with reproducer files:
1. **`ca_verify.py` false positive.** It counts distinct tuples without a range check, so the
   rows `00, 01, 10, 22` "verify" as CA(4; 2, 2, 2) although (1, 1) is missing. The C version and ours
   reject the file (exit 2).
2. **1-based shift rules differ.** Python shifts whenever min = 1; C only when the symbols span exactly
   1..v. We never shift.
3. The C version doesn't check v ≤ 127 (it stores symbols as int8).

Our pipeline is safe: provenance uses the ca-tools **C** build, and our verifier rejects out-of-range
symbols. There is a regression test for item 1.

A GitHub issue draft for item 1 is in `docs/upstream/ca-tools-issue-python-range-check.md`. It is short,
with the reproducer, both outputs and a suggested range check, which we tried on a local copy. **Not posted.**
The owner confirmed independently that the bug is present at ca-tools commit 563a2b4.

## What didn't work / caveats

- **CPHF search found nothing.** Five 2-row (S)CPHF targets, 100 minutes in total, all unsolved
  (best 2–47 uncovered t-sets). The only CPHF reproductions are therefore the algebraic ones (RMS, Bush).
  A smarter search (exhaustive over orbits, or SAT on the determinant constraints) could be a Phase 4
  experiment, but it is exploration, not the main idea.
- **Doubling targets in tier A need unpublished ingredients.** The t = 3, v = 3 and v = 6 doubling
  records double strength-3 arrays from "Cover starter (Colbourn, Torres-Jimenez)", "Torres Jimenez" and
  SA papers, with strength-2 arrays from Nurmela's tabu search. None of these are available, so those rows
  could not be rebuilt. The formula check (`docs/phase-2/fits.md`) shows these table values equal
  N3 + (v−1)·N2 of the table's own ingredients. The exceptions are CAN(3, 14, 6) and CAN(3, 16, 6), which
  are "postop NCK" and sit 2 and 1 rows below the formula.
- **RMS paper not read directly.** The construction came from a follow-up paper's restatement. It matches
  the table for every q built. Both lemmas are now proved by us, but we have not compared our proof with RMS's.
- **CPHF search outcomes are machine-dependent.** Seeds are fixed, but each run stops at a 10-minute
  limit, so step counts (842,752 to 2,000,000 in the log) depend on the machine. No arrays came from
  search, so no saved result depends on this.
- **Big fields are slow.** GF(13³) takes 29 s to build with our tables, and verifying RMS q = 11 takes
  ~50 s. This is fine for now and would need a log-table field for q ≥ 13.
- The t = 2 "orthogonal array fuse" rows (v = 16, 24) use Colbourn's 3-row Bose fusion, which was not implemented.

## Review gate (docs/METHOD.md §12), 2026-10-25

A fresh reviewer sub-agent got docs/METHOD.md, this report and the repo, but no working notes. It re-derived
every count from the sidecars and CSVs, re-ran `fuse_analysis.py` (output unchanged) and the test suite
(232 passed), and re-verified 12 saved arrays with both verifiers (8 chosen at random with seed 20261025,
plus large ones and ones with don't-cares). All of those passed. It re-checked the proofs line by line
and found no mathematical gaps. It found **no blockers**. Its findings and what was done:

| # | finding | fix |
| --- | --- | --- |
| 1 | Report said 217 tests | Corrected to 232 at review time. |
| 2–3 | Stale "reversal lemma unproved" text in this report, `phase-2-constructions.md` and the RMS note | Updated: the lemma is proved in `rms-column-reversal.md`. |
| 4 | Three counting claims (cyclotomy fits, CK doubling matches, CCL 52/75) had no committed script | Added `scripts/phase2_fits.py`, output in `docs/phase-2/fits.md`: cyclotomy 50 rows, one fit each; doubling **111 of 117** (not "almost all"; 3 postop rows below, 3 v = 20 rows above the formula, the latter logged as a Phase 4 lead); CCL 52 of 75. Notes now cite it. |
| 5 | `test_ck_doubling_needs_all_shifts` dropped only one block | The test now drops each shift block in turn. |
| 6 | `test_rms_halves_alone_are_not_covering` tested only M | It now tests M and M′. |
| 7 | Field-test claim vague; large GF(q³) used for records not axiom-tested | Wording lists the exact fields. Added sampled axiom tests (200k triples) for GF(7³), GF(8³), GF(9³). GF(11³) is stated as untested. |
| 8 | Provenance: our verifier checked the in-memory array; dirty flag ignored `data/`; ca-tools binary unrecorded | `save()` now re-reads the written file. The dirty flag covers `data/` and `third_party/`. Sidecars record sha256 of the ca-tools source and binary. Arrays were regenerated. Also confirmed the vendored ca-tools files are byte-identical to upstream 563a2b4. |
| 9 | CPHF search outcomes depend on machine speed (time limit) | Stated in caveats. No saved result depends on it. |
| 10 | "Different α give equivalent arrays" unproved | Reworded: any primitive α works, and equivalence is not claimed. |

## Next step (after review)

Prove RMS Lemma B (see `docs/proofs/rms-column-reversal.md`).
Re-check first whether anyone has reviewed or published on it.

# Phase 1: Foundation

Date: 2026-10-24 · Status: **done, awaiting owner review**

## Summary

- Our own verifier exists in three forms: a plain Python reference, a fast numpy version and a C version.
  It also has a command line. Exhaustive negative tests all fail as they should.
- **All five verifiers agree on all 118 test arrays**: our three, plus ca-tools' `ca_verify.py` and `ca_verify.c`.
  Of those arrays, 46 are covering and 72 have gaps. Every array with a known expected answer got that answer.
- `records.py` answers best-known N for any (t, k, v), loads N as an integer, and checks
  the catalogue's staircase shape.
- All 918 entries for t = 3–4, v = 3–6 (254 distinct Source labels) were classified with Grömping's
  2026 report as the key. 809 are classified and 109 are left `unclassified` with a reason. A ranked list of
  186 greedy/recursive targets exists (`docs/phase-1/targets.md`).
- 55 tests pass locally on Windows (Python 3.13). CI was not run (manual-only, to save minutes).

## Owner's adjustments: how each was handled

1. **N as integer.** `ca.records.load` converts N with an integrality check and fails on any
   non-integral value. Tests assert all 13,641 raw values are integral and that loaded N are `int`.
2. **docs/METHOD.md k range.** Updated. In fact k reaches 20,000 **only for t = 2**; t = 3–6 stop at 10,000
   (this matches the report, Sec. 2). docs/METHOD.md and `SOURCE.json` now say exactly that.
3. **Labels classified only for t = 3–4, v = 3–6, keyed on Report-2026-001.** The key is
   `data/source_map/source_families.csv` (44 label patterns plus one row for the trivial k = t case; each row
   has report page/cluster, reference, confidence and notes).
   `docs/phase-1/label_classification.csv` lists every label with its result. Uncertain labels are
   `unclassified`, never guessed (details below).
4. **C compiler first.** No native compiler on PATH (no gcc/clang/cl). MSYS2 has only a stub
   `C:\msys64\etc` folder. **WSL Ubuntu 24.04 already has gcc 13.3**, and docs/METHOD.md §6 allows WSL, so
   nothing was installed. `scripts/build_c.py` uses a native compiler when one exists and falls back to WSL gcc.
   The Python verifier was built first, as asked.
5. **CI manual.** Untouched. Tests run locally before the push.

## Verifier (`ca/verify/`)

| Piece | What it is |
| --- | --- |
| `core.verify_reference` | Plain Python, one set per column set. Written to be obviously right. |
| `core.verify` | numpy: encodes each row's t-tuple as an integer and bins many column sets per `bincount`. |
| `ca_check.c` | Written from scratch (not derived from ca-tools). Single-threaded bitmap per column set; manifest mode checks many files in one process (one WSL start). |
| `cbackend.py` | Runs the C binary natively or via `wsl`, translating paths. |
| `python -m ca.verify FILE t v` | CLI with ca-tools' exit codes (0 / 1 / 2). |

Rules: symbols must be 0..v−1 (no 1-based auto-shift). Don't-care tokens (`* - x NA -1`) follow the
ca-tools / caverify 0.2.0 "promise" rule. The package still imports nothing from the rest of `ca`,
and the Phase 0 AST test enforces this.

**Negative tests** (all fail as required): every single-row deletion and every single-cell change of
OA(9; 2, 4, 3) (9 + 72 cases); over-claimed t on OAs for q = 3, 5; over-claimed v; a needed cell
turned into a don't-care. Format errors (ragged, out-of-range, bad token, empty, k < t, v < 2) exit 2.
Reference and numpy agree on 300 random arrays with don't-cares, including gap counts and examples.

**Shared test set** (`tests/data/crosscheck/`, 118 arrays, ~0.6 MB, regenerated deterministically by
`scripts/make_test_arrays.py`, seed 20261024):

| kind | count | expected |
| --- | ---: | --- |
| Bush OAs, q ∈ {2,3,5,7,11}, t ≤ 4 | 9 | pass |
| known CA(5; 2, 4, 2) | 1 | pass |
| OA with an extra all-don't-care row | 8 | pass |
| OA over-claimed t, row dropped, cell changed, needed cell → don't-care | 35 | fail |
| fused OAs (CKRS Lemma 3.1), CA(q²−2; 2, q+1, q−1), q = 3, 5, 7, 11 | 4 | left to verifiers (all verified) |
| random arrays (half near v^t, half generous) | 61 | left to verifiers (24 cover) |

Result of `python scripts/crosscheck.py`: **0 disagreements, 0 expectation misses** across
ours-ref, ours-numpy, ours-C, catools-py, catools-C. Per-array results: `docs/phase-1/crosscheck.csv`.

Speed on larger arrays (this laptop; C runs through WSL, timings include process start):

| array | ours numpy | ours C (1 thread) | ca-tools C (4 threads) |
| --- | ---: | ---: | ---: |
| Bush OA(1331; 3, 12, 11) | 0.01 s | 0.15 s* | 0.08 s |
| Bush OA(28561; 4, 14, 13) | 1.34 s | 0.17 s | 0.38 s |
| random 400 × 60, t = 3, v = 3 | 0.42 s | 0.15 s | 0.10 s |
| random 900 × 30, t = 4, v = 3 (gaps) | 0.99 s | 0.17 s | 0.10 s |

\* The first WSL call of a session took 2.9 s (WSL waking up), and later calls ~0.15 s.

## Records (`ca/records.py`)

`best_known(t, k, v)` returns the first row with k′ ≥ k. It returns the trivial v^t for k = t, `None` beyond the
table, and raises for k < t. It is tested against brute force on every (t, v) slice. Loading fails if any slice
breaks the strict staircase; none does. CLI: `python -m ca.records best|sources|families`.
Spot check: CAN(3, 20, 4) ≤ 127 from Raaphorst–Moura–Stevens, matching 2q³ − 1 at q = 4.

## Label classification and target list

How it was done: Appendix B of the report was parsed and **all 254 labels matched their
cluster automatically**. Families were then assigned by hand from Appendix A and Secs. 5–7, one row per
base label (modifiers `fuse` / `postop NCK` split off). Confidence levels:

| family | stated | probable | entries |
| --- | ---: | ---: | ---: |
| cphf | 449 | | 449 |
| greedy | 68 | 45 | 113 |
| algebraic | 94 | 10 | 104 |
| recursive | 73 | | 73 |
| metaheuristic | 61 | | 61 |
| transformation | 9 | | 9 |
| **unclassified** | | | **109** |

"Probable" means the report hedges but every plausible reading gives the same family:
Density Cyclic → greedy, Cyclotomy shift/mult/Torres-Jimenez → algebraic. Each is flagged in the notes.

**Unclassified (109)**, with reasons in the key:
- Cohen-Colbourn-Ling (75): could be the Theorem 3 recursion or augmented annealing; the report can't tell.
- Torres Jimenez / Torres-Jimenez (18): source not identified.
- Cover starter (Colbourn, Torres-Jimenez) (6): not located.
- PGL (5): construction not described in the report.
- Cyclotomy shift (AG+TJ+H) (3): the only matching reference is a simulated-annealing paper.
- Cyclic (Colbourn) (2): reference unknown.

**Target list**: 186 entries held by greedy or recursive methods. Tier A has 111 (pre-2015) and tier B
has 75 (2015+ or year unknown), with smaller N first within a tier. The full list is in `docs/phase-1/targets.csv`,
and the explanation and small-k shortlist are in `docs/phase-1/targets.md`. Highlights:
- Chateauneuf–Kreher doubling (2002) holds small-k entries at t = 3: v = 3 (k = 28–40, N = 75–89),
  v = 5 (k = 12, N = 225, a 40-row jump from k = 10), and v = 6 (k = 12–20).
- CAN(4, 6, 6) ≤ 1653 (Augment OA, 2014) right after an OA at k = 5 (N = 1296).
- t = 4, v = 6 is dominated by greedy methods: 40 density-based (2014) and 68 post-optimised NIST IPOG-F rows.

**Open question §11 answered for this range**: t = 3, v = 6 has the largest pre-2015 share (84%,
mostly CCL 2008). t = 3, v = 3, t = 4, v = 3 and t = 4, v = 6 are about 50%, but much of that in
t = 4 is cyclotomy (2010, algebraic, not soft). The v = 4 and v = 5 slices were re-set by CPHF methods after 2015.

## What didn't go well / caveats

- **The classification is only as good as the report**, which calls itself work-in-progress. 109 entries
  (12%) are unclassified, including 75 CCL entries that may well be recursive targets.
- **"Probable" greedy carries weight**: all 45 Density-Cyclic rows in tier A rest on the report's
  "presumably Colbourn (2014a)". The family is safe; the year (and so the tier) is the report's guess.
- **"Old" is judged by the reference year of the final step**, not of the ingredients. For example,
  `IPOGF postop MPO (TJ-RC)` is tier B (2017) although the arrays it improved are 2008 greedy arrays.
- **The ranking is a work order, not a gap estimate.** Ordering by N puts large-k t = 3, v = 3 entries
  high just because v^t is small. Phase 4 should filter by k first; the small-k shortlist does that.
- The C path on Windows depends on WSL. The first WSL call of a session costs ~3 s.
- Python 3.11 not tested locally (only 3.13 installed); CI not run.
- To read the PDF, `pypdf` was installed into a throwaway venv in the session scratch folder,
  not into the project.

## Files added or changed

`ca/verify/{core.py, __init__.py, __main__.py, ca_check.c, cbackend.py}`, `ca/records.py`,
`ca/sources.py`, `data/source_map/source_families.csv`, `third_party/ca-tools/` (pinned, MIT, with
`SOURCE.md`), `scripts/{build_c.py, make_test_arrays.py, crosscheck.py, make_targets.py}`,
`tests/{test_verify.py, test_records.py}`, `tests/data/crosscheck/`, `docs/phase-1/`, README,
docs/METHOD.md (§3 k range), `data/snapshot/SOURCE.json` (k-range note).

Regenerate everything:

```
python scripts/build_c.py && python scripts/make_test_arrays.py && python scripts/crosscheck.py && python scripts/make_targets.py && python -m pytest
```

## Next step (Phase 2, after review)

Reproduce 10–20 table entries exactly: Bush OAs (already used as test data, to be moved into
`ca/constructions/` with provenance), fuse and derive, cyclotomy (Colbourn 2010), the RMS base
construction, and one CPHF construction (WCS IPO CPHFs are downloadable). Two decisions would help first:
whether to read CCL (2008) to settle its 75 entries, and whether to keep the "probable" tier or treat it as
unclassified.

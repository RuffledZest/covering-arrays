# Covering arrays: verified constructions and a new record

[![Code: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)
[![Docs: CC BY 4.0](https://img.shields.io/badge/docs-CC%20BY%204.0-lightgrey.svg)](LICENSE-docs.md)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)
![Record: CA(63; 3, 21, 3)](https://img.shields.io/badge/record-CA(63%3B%203%2C%2021%2C%203)-orange.svg)

This repository builds and checks **covering arrays**, the mathematical objects behind combinatorial
software testing. It reproduces dozens of published records from their constructions, with a certificate
for each one. It also contains one new record: a **CA(63; 3, 21, 3)**, three tests fewer than the previous
best of 66. That array was accepted into the community's table of best-known covering arrays in October 2026.

Everything here can be checked: every array is saved as plain text, re-verified by two independent
programs, and comes with a record of how it was made.

---

## The problem in one picture

Suppose a program has 4 settings (browser, OS, network, language) and each has 3 options. Testing every
combination takes 3⁴ = 81 tests. But most bugs are triggered by just one or two settings interacting. If
the goal is to test every **pair** of options together at least once, 9 tests are enough:

![A 9-test covering array for 4 settings with 3 options; every pair of options for OS and Language appears](docs/figures/what-is-a-covering-array.svg)

That table is a **covering array**. In general a **CA(N; t, k, v)** is a table with N rows (tests) and
k columns (settings), each cell holding one of v values. It must satisfy one rule: pick **any** t columns,
and **every** one of the vᵗ possible value combinations appears in at least one row. The number t is the
*strength*: t = 2 covers every pair, t = 3 every triple, and so on.

The open question is always the same: **what is the smallest N that works?** It is called CAN(t, k, v), and
it is unknown for almost every t, k and v. Researchers keep tables of the best-known sizes and improve
them one entry at a time.

## Why it matters

The US National Institute of Standards and Technology (NIST) studied failures in real software and found
that most were caused by one or two parameters, fewer by three or more, and all or nearly all by at most
six ([NIST, *Interactions involved in software failures*][nist-interactions]; Kuhn, Wallace & Gallo 2004).
So a test suite that covers every combination of t settings, for small t, catches nearly all such bugs.
A covering array is exactly such a test suite, and a good one needs very few tests.

Our record array covers all 3-way interactions of 21 settings with 3 options each. Exhaustive testing
would take 3²¹ ≈ 10.5 billion tests. The covering array takes **63**. The figure below compares it with
tests drawn at random:

![Coverage of 3-way combinations: the covering array reaches 100% at 63 tests; random tests need about 290](docs/figures/coverage-vs-random.svg)

*Simulated with `scripts/make_figures.py` (seed 2026). After 63 random tests about 91% of the 35,910
combinations are covered; covering all of them takes about 290 random tests (237–425 over 50 runs).*

A covering array is built once and reused by everyone who needs that size, so one fewer row saves
work in every test suite built from it.

## The new record: CA(63; 3, 21, 3)

For strength 3, 3 options and **21 settings**, the best size on record was 66 tests. It is listed in the
Colbourn tables (Nov 2024 snapshot) as "Cyclic (Colbourn)", and Smolen's successor table had the same value.
This project found an array with **63**:

![Best known number of tests for strength 3 with 3 options, k = 4 to 40; the k = 21 entry drops from 66 to 63](docs/figures/record-t3-v3.svg)

- **Status:** accepted into Christopher Smolen's table of best-known covering arrays on 2026-10-31
  ([ca-tools PR #3][smolen-pr]). His own checks verified it (status `exceeds_snapshot`, previous best 66).
- **Array:** [`arrays/cyclic_starter_B_n20.txt`](arrays/cyclic_starter_B_n20.txt), with provenance in
  [`arrays/cyclic_starter_B_n20.json`](arrays/cyclic_starter_B_n20.json).
- **Full write-up:** [`docs/results/CA63_3_21_3.md`](docs/results/CA63_3_21_3.md). **Proof:**
  [`docs/proofs/cyclic-starter.md`](docs/proofs/cyclic-starter.md).

### How it is built

The array has a lot of symmetry. It comes from a single string of 20 symbols (the *starter*):

![The 63 × 21 array drawn as colored cells: three blocks of 20 rotated copies of one starter, plus 3 constant tests](docs/figures/ca63-structure.svg)

- Take the starter **x = 01210221211222201110** and write it down in each of its 20 rotations.
- Make three copies of those 20 tests, adding 0, 1 and 2 (mod 3) to every symbol.
- Add a 21st setting that holds the copy number, then add 3 constant tests (all 0s, all 1s, all 2s).

That gives 3 × 20 + 3 = 63 tests. Because of the rotation symmetry, checking strength 3 does not require
looking at all 1,330 triples of columns. It reduces to two short difference conditions on x; the proof
is in [`docs/proofs/cyclic-starter.md`](docs/proofs/cyclic-starter.md). A C program searched all 3²⁰
starters exhaustively and found 32 that work (with x₀ = 0).

### What the record is and is not

- It improves **one** entry, k = 21. The same family gives 60 at k = 20, which is worse than the table's 59,
  and it has no solution at k = 22.
- It is most likely an **unrecorded member of a known family**, the one-starter cyclic arrays behind
  Colbourn's unpublished neighbouring entries, found by trying a neighbouring variant. It is not a new
  method. A closely related variant reproduces Colbourn's 66 at k = 22 exactly but has no solution at k = 21.
- The novelty check is **complete as far as public sources allow**: the Nov 2024 snapshot, Smolen's table,
  the NIST library, Dwyer's database, a web/arXiv/GitHub search and the archived parts of Torres-Jimenez's
  repository. Some of that repository was never archived, and the construction behind "Cyclic (Colbourn)"
  is unpublished. An earlier unrecorded array of this size therefore cannot be ruled out.
- No other table entry improves as a result. The downstream recursions were recomputed and none beats the
  table (see the write-up).

### Rebuild and verify it yourself

```
python -c "from ca.constructions.cyclic_starter import cyclic_starter_array as c; import numpy as np; np.savetxt('ca63.txt', c('01210221211222201110', 3, 'B'), fmt='%d')"
python -m ca.verify ca63.txt 3 3                       # our verifier
python third_party/ca-tools/ca_verify.py ca63.txt 3 3  # Smolen's independent verifier
```

Both commands should print `VERIFIED`. Delete any row of `ca63.txt` and both should report missing
triples instead.

## What else is in here

| | count | what it shows |
| --- | ---: | --- |
| Table entries rebuilt exactly from their constructions | 46 | Bush orthogonal arrays, Chateauneuf–Kreher doubling, Raaphorst–Moura–Stevens (RMS), CPHF expansion, cyclotomy, cyclic starters, symbol fusion |
| Ingredients matched (CA(15; 2, k, 3), k = 11–18) | 12 | a cyclic-invariant SAT encoding solves in seconds what plain SAT could not |
| Documented negative results, kept as evidence | 10 | e.g. fusion to 6 symbols never beats a v = 6 record |
| New record | 1 | CA(63; 3, 21, 3) |

Each saved array has a sidecar `.json` with its construction, parameters, date, both verifiers' output and
the table value at the time. The full list with statuses is in [`docs/RESULTS.md`](docs/RESULTS.md).

Other things worth knowing about:
- **Verifiers**: a pure-Python reference, a vectorised numpy version and a C version. Together with ca-tools'
  two verifiers, all five agree on 118 shared test arrays, including arrays that are deliberately broken.
- **Proofs** in [`docs/proofs/`](docs/proofs/): Bush, doubling, fusion, CPHF expansion, the RMS column-reversal
  lemma, and the cyclic- and orbit-starter conditions. Unproved steps are flagged.
- **Reading notes** on each construction in [`docs/reading-notes/`](docs/reading-notes/).
- **A bug found in ca-tools' Python verifier** (it accepted out-of-range symbols). It was reported upstream
  ([`docs/upstream/`](docs/upstream/)).
- **Negative results**, written up as carefully as the positive one. One example: the table's bound
  CAN(3, 128, 6) ≤ 762 could not be supported (its construction gives 768); Smolen had found this first.

## How the work was done

The work ran in phases. Each phase ended with a report in [`docs/phase-reports/`](docs/phase-reports/) and a
review by a fresh reviewer that re-ran every number. It was done with an AI assistant (Claude, by Anthropic).
That is why the rules are strict: nothing is trusted because of who or what produced it.

- Every array must pass our own verifier **and** an independent third-party one.
- Our verifier imports nothing from the construction or search code, and a test enforces this.
- Every construction needs a written proof, not just examples that happen to work.
- "Improved" is used only after checking every public source; otherwise the words are "reproduced" or
  "matched".
- Every result can be regenerated from a single command with fixed seeds.

The rules in full are in [`docs/METHOD.md`](docs/METHOD.md). The project also follows
[CPro1](https://arxiv.org/abs/2505.23881)'s lesson that blind AI-generated search fails on this problem:
the record came from a structured, exhaustive search inside a known algebraic family, not from heuristics.

## Getting started

Requires Python 3.11+ and numpy. Works on Windows, macOS and Linux.

```
python -m venv .venv
.venv\Scripts\activate          # Windows; use `source .venv/bin/activate` elsewhere
python -m pip install -e ".[dev]"
python -m pytest
```

**Verify any array** (one row per line, symbols 0..v−1 separated by spaces or commas):

```
python -m ca.verify path/to/array.txt t v      # exit 0 verified, 1 gaps, 2 error
```

**Optional C speed-up** for the verifier and search kernels:

```
python scripts/build_c.py
```

This uses `gcc`, `cc` or `clang` from PATH (MinGW-w64, MSYS2), or MSVC `cl`. On Windows without one it uses
`gcc` inside WSL. With no compiler at all, everything still works on the pure-Python path and the C tests
are skipped.

**Look up the best-known size** for any (t, k, v) in the Nov 2024 snapshot:

```
python -m ca.records best 3 21 3        # best-known N for CA(N; t=3, k=21, v=3)
python -m ca.records families 3 3       # which method families hold the t=3, v=3 entries
```

**Other scripts:**
- `python scripts/reproduce_phase2.py` rebuilds the Phase 2 records.
- `python scripts/crosscheck.py` runs all verifiers on the shared test set.
- `python scripts/make_figures.py` redraws the figures in this README.

## Repository layout

```
ca/verify/          independent verifiers (Python reference, numpy, C)
ca/gf/              finite-field arithmetic GF(q), exhaustively tested
ca/constructions/   Bush, doubling, fusion, RMS, CPHF, cyclotomy, cyclic and orbit starters
ca/search/          exhaustive and SAT search for small ingredients
ca/records.py       best-known lookup (Colbourn snapshot + Smolen's table)
arrays/             verified arrays + provenance .json
data/snapshot/      pinned copies of the public record tables (sha256-checked)
docs/               results, phase reports, proofs, reading notes, figures, method
third_party/        ca-tools' verifiers (MIT), used as the independent check
tests/              about 300 tests, including negative tests for every verifier
```

## About this repository

This is the public version of a private working repository. The commit history is the real one, with
its real dates, but it was filtered before publication: private correspondence and internal planning notes
were removed from every commit, and so was Phase 3, a review of a third-party construction. Commits that
only touched that material were dropped. As a result:
- commit hashes cited in reports and in the `git_commit` field of provenance files refer to the original
  repository;
- older commits cite the project brief under its former name, `CLAUDE.md`; its public version is
  [`docs/METHOD.md`](docs/METHOD.md).

## Citing

If you use the CA(63; 3, 21, 3) array or the code, please cite this repository
(see [`CITATION.cff`](CITATION.cff)) and Smolen's table, where the record is maintained.

## Licence

- Code: [MIT](LICENSE).
- Documentation and figures: [CC BY 4.0](LICENSE-docs.md).
- `third_party/ca-tools/` and the table snapshots in `data/snapshot/` come from
  [ca-tools](https://github.com/chrispbsmolen/ca-tools) (MIT, © Christopher Smolen), and their licence is
  included.

## Acknowledgements and references

- Charles Colbourn's covering array tables, the historic reference for best-known sizes. They are preserved
  by Ulrike Grömping ([CAs](https://github.com/ugroempi/CAs), [technical report][groemping]).
- Christopher Smolen's [ca-tools](https://github.com/chrispbsmolen/ca-tools) and
  [successor table](https://chrispbsmolen.github.io/ca-tools/), which supplied the independent verifier
  and maintains the record.
- J. Torres-Jimenez, I. Izquierdo-Marquez, H. Avila-George, *Methods to construct uniform covering arrays*,
  IEEE Access (2019).
- K. Sarkar, C. J. Colbourn, *Upper bounds on the size of covering arrays*,
  [arXiv:1603.07809](https://arxiv.org/abs/1603.07809).
- S. Raaphorst, L. Moura, B. Stevens, *A construction for strength-3 covering arrays from linear feedback
  shift register sequences*, Designs, Codes and Cryptography 73 (2014) 949–968.
- D. R. Kuhn, D. R. Wallace, A. M. Gallo, *Software fault interactions and implications for software
  testing*, IEEE Transactions on Software Engineering 30(6) (2004) 418–421.
- NIST, [Automated combinatorial testing for software][nist].

[nist]: https://csrc.nist.gov/Projects/automated-combinatorial-testing-for-software
[nist-interactions]: https://csrc.nist.gov/Projects/automated-combinatorial-testing-for-software/combinatorial-methods-in-testing/interactions-involved-in-software-failures
[smolen-pr]: https://github.com/chrispbsmolen/ca-tools/pull/3
[groemping]: https://www1.bht-berlin.de/FB_II/reports/Report-2026-001.pdf

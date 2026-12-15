# Research method and working rules

This is the public version of the brief the project worked to. Code comments, tests and reports cite it
as "METHOD.md §N"; the section numbers are those of the original brief, and the sections that only
concerned private correspondence and planning were left out. (Older commits cite the same sections under
the brief's earlier file name, `CLAUDE.md`, which is not part of this public repository.)

The work was done by RuffledZest with an AI assistant (Claude, Anthropic). The rules below exist
largely *because* of that: every claim rests on certificates that can be checked without trusting
whoever (or whatever) produced them.

## 1. Mission

Make real, verifiable progress on covering arrays. The goal is to contribute, not to own. Every result is a
checkable certificate: an actual array plus a proof or verification. Progress is measured in known records
reproduced, arrays independently verified, entries matched or improved (with certificates), and constructions
implemented that others can reuse.

## 2. The problem in brief

A covering array **CA(N; t, k, v)** is an N × k array over symbols {0, …, v−1} such that for **every** choice of
t columns, **every** one of the v^t possible t-tuples appears in at least one row. Rows are tests, columns are
parameters, v is the number of values per parameter and t is the interaction strength. **CAN(t, k, v)**, the
smallest such N, is unknown for almost all parameters, so the community tracks best-known upper bounds.
Always N ≥ v^t.

## 3. Reference data

- **Colbourn tables**: the historic best-known values for 2 ≤ t ≤ 6, 2 ≤ v ≤ 25 (k up to 20,000 for t = 2 and
  10,000 for t = 3–6). No longer online; a November 2024 snapshot is preserved by Ulrike Grömping
  (<https://github.com/ugroempi/CAs/blob/main/ColbournTables.md>) and in machine-readable form as
  `colbourn_catalogue.csv` in Christopher Smolen's [ca-tools](https://github.com/chrispbsmolen/ca-tools) (MIT).
  A row means "with N runs, up to k columns are achievable"; the best N for a given k is the smallest N whose
  row has k' ≥ k.
- **Successor table**: Smolen's collection of best-known covering arrays,
  <https://chrispbsmolen.github.io/ca-tools/>, which accepts verified submissions.
- **Verifiers**: ca-tools' `ca_verify.c` / `ca_verify.py`, used here as the independent second check.
- **Constructions in code**: Grömping's R package [CAs](https://github.com/ugroempi/CAs) and her technical
  report (<https://www1.bht-berlin.de/FB_II/reports/Report-2026-001.pdf>).

## 4. Lessons that shape the approach

1. **Blind AI-generated search does not work here.** CPro1 (<https://arxiv.org/abs/2505.23881>) had a reasoning
   model write and tune about 1,000 search heuristics per problem; it failed on covering arrays.
2. **Structured constructions do work.** The edge is algebra and structure: finite fields, projective geometry,
   cyclotomy, covering perfect hash families (CPHFs), cyclic symmetry, recursive and product constructions.
   Search (SAT, exhaustive enumeration) is a tool for small ingredients and exploration.
3. **The verifier is the source of truth.** Nothing counts until an independent checker confirms it.
4. **Which method holds a record depends on size.** Entries set by old greedy or recursive methods are the
   softest targets.

## 5. Working rules

- **Verification**: our own verifier lives in `ca/verify/` and imports nothing from construction or search code
  (a test enforces this). Every saved array must pass **both** our verifier **and** ca-tools' `ca_verify`.
  Negative tests (removing a row, changing a cell, over-claiming t) must fail.
- **Provenance**: every saved array has a sidecar `.json` with t, k, v, N, construction and parameters, git
  commit, random seed (if any), date, both verifiers' results and the best-known N at the time.
- **Novelty words**: "improved" means smaller N than the Nov 2024 snapshot **and** Smolen's current table
  **and** anything found by a quick arXiv/GitHub search, with all three checks recorded. Otherwise the word is
  **reproduced** (same N and k as a table row) or **matched** (same N, the table row has larger k).
- **Proofs**: an algebraic construction needs a written proof in `docs/proofs/`, not just verified instances.
  Any step not fully proved is flagged, never papered over.
- **Reproducibility**: deterministic seeds; every result regenerable from one command.
- **Honesty**: say clearly when something failed, was slower than hoped, or turned out to be known already.
  A negative result written up properly is a good result.

## 6. Environment

Python 3.11+ is the main language, with C for hot loops (verifier, search kernels). Everything runs on Windows,
macOS and Linux; without a C compiler the pure-Python path is used and the C tests are skipped. Arrays larger
than 5 MB are not committed; the script and seed that regenerate them are.

## 7. Repository layout

```
ca/verify/          independent verifier (Python reference, numpy, C)
ca/gf/              finite-field arithmetic, exhaustively tested
ca/constructions/   one module per construction, with references
ca/search/          SAT / exhaustive search tools (exploration only)
ca/records.py       best-known lookup in the snapshot and in Smolen's table
arrays/             verified arrays + provenance .json
data/snapshot/      pinned copies of the public record tables
docs/               phase reports, proofs, reading notes, result notes
tests/
```

## 8. Phases

0 Setup · 1 Foundation (verifiers, records lookup, target list) · 2 Reproduce known records · 3 *(a review of
a third-party construction; not part of the public repository)* · 4 Extend (structured search for ingredients)
· 5a/5b Cyclic family, reruns, consolidation. Each phase ends with a report in `docs/phase-reports/`.

## 11. Open questions tracked

- Which (t, v) slices have the most entries still held by pre-2015 methods? (Answered in Phase 1,
  `docs/phase-1/targets.md`.)
- What evidence does Smolen's collection require for a submission? (Answered before the CA(63; 3, 21, 3)
  submission: his `submissions/README.md` and `tools/check_submission.py`.)

## 12. Review gate

At the end of each phase a fresh reviewer (a separate AI agent given only this brief, the phase report and the
repository, not the working notes) re-runs every number in the report and the full test suite, re-verifies a
random sample of saved arrays with both verifiers, looks for tests that check nothing, proofs with unproved
steps and claims stronger than the evidence, and checks every rule in §5. Its findings and the fixes are
listed in each phase report. Anything public or outbound, any claimed improvement over a record, and any
overrun of a stated compute budget stopped for a human decision.

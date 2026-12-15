# Phase 0: Setup

Date: 2026-10-24 · Status: **done, awaiting owner review**

## What was done

- Private GitHub repo (the original working repository), with the project brief (now `docs/METHOD.md`) at the root.
- Layout from docs/METHOD.md §7: `ca/{verify,gf,constructions,search}`, `ca/records.py`, `arrays/`,
  `data/snapshot/`, `docs/{phase-reports,proofs,reading-notes}`, `tests/`, plus `scripts/`.
  The `ca` modules are docstring-only placeholders; real code starts in Phase 1.
- Packaging: `pyproject.toml` (Python ≥ 3.11, numpy; `pytest` in the `dev` extra). Install with
  `python -m pip install -e ".[dev]"`.
- Snapshot: `data/snapshot/colbourn_catalogue.csv` from ca-tools, **pinned to commit
  `13f6d06a`** (the last commit touching the file, 2026-08-03), fetched 2026-10-24. URL, commit,
  sha256, size, row count, semantics and MIT licence are in `data/snapshot/SOURCE.json`; the licence
  text is in `LICENSE-ca-tools.txt`. `python scripts/fetch_snapshot.py` re-downloads and checks the hash;
  `--check` verifies the local copy only.
- `.gitattributes` keeps `data/snapshot/**` and `arrays/**` byte-exact (no CRLF conversion), so
  hashes match on every platform.
- CI: GitHub Actions workflow `tests`.

## Tests (10, all passing)

- Every `ca` subpackage imports; numpy works.
- Snapshot sha256 and byte count match `SOURCE.json`.
- Snapshot shape: header `t,v,k,N,Source`, 13,641 rows, t ∈ {2..6}, 2 ≤ v ≤ 25, k ≥ t, N integral,
  and **N ≥ v^t for every row** (trivial lower bound, a cheap sanity check on the data).
- Verifier independence (docs/METHOD.md §5): an AST scan fails if anything under `ca/verify/` imports
  from `ca.*` outside `ca.verify`. It passes trivially now and guards Phase 1.

## Numbers / evidence for "done when"

| Check | Result |
| --- | --- |
| Local install + pytest, Windows 11, Python 3.13.14 | 10 passed |
| **Fresh `git clone`** into a new folder, new venv, install, pytest (Windows) | 10 passed |
| GitHub Actions on first push (Windows 3.11, Windows 3.13, Ubuntu 3.11) | all green, ~20–40 s each |

## What didn't go to plan / notes

- **CI minutes.** The owner's Actions quota is nearly used up (~1,815 of 2,000 min this cycle).
  The first push ran 3 jobs (roughly 5 billed minutes, as Windows bills 2×). CI is now
  **manual only** (`workflow_dispatch`), one Ubuntu job by default with an opt-in Windows job.
  The working rule is to run pytest locally on Windows before every push.
- Python 3.11 was not tested locally (only 3.13 is installed); it passed on the one CI run.
- Snapshot quirks recorded in `SOURCE.json`: `N` is stored as a float string (`4.0`), and `k` goes
  up to 20,000, not the 10,000 docs/METHOD.md mentions. `records.py` must handle both.
- The snapshot has 2,287 distinct `Source` strings, which is free text. Phase 1 will need a mapping
  from source string to method family (algebraic / CPHF / recursive / greedy / metaheuristic) to build
  the target list. Expect manual work there.
- No C toolchain check yet; that belongs with the C verifier in Phase 1.

## Next step (Phase 1, after review)

Independent Python verifier + C version with negative tests; cross-check against ca-tools
`ca_verify`; `records.py`; ranked target list for t = 3, 4 and v = 3–6.

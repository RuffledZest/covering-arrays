# covering-arrays

Private research repo: verified covering-array constructions with provenance.
See `CLAUDE.md` for the mission, rules and phase plan.

## Setup (Windows, macOS, Linux)

Requires Python 3.11+.

```
python -m venv .venv
.venv\Scripts\activate        # Windows; use `source .venv/bin/activate` elsewhere
python -m pip install -e ".[dev]"
python -m pytest
```

## Verifying an array

```
python -m ca.verify path/to/array.txt t v      # exit 0 verified, 1 gaps, 2 error
```

One row per line, symbols 0..v-1 separated by spaces or commas; `*`, `-`, `x`, `NA` or `-1` mark
don't-care entries.

### C verifier (optional, faster)

```
python scripts/build_c.py
```

This uses a native compiler if there is one on PATH (`gcc`/`cc`/`clang` from MinGW-w64 or MSYS2,
or MSVC `cl` from a Developer Prompt). On Windows without one, it falls back to `gcc` inside WSL and
runs the binary through `wsl` (`wsl --install -d Ubuntu-24.04`, then `sudo apt install gcc`).
With no compiler at all, everything still works on the pure-Python path and the C tests are skipped.

`python scripts/crosscheck.py` runs our verifiers and ca-tools' on the shared test set in
`tests/data/crosscheck/` (regenerate it with `python scripts/make_test_arrays.py`).

## Records lookup

```
python -m ca.records best 3 20 4        # best-known N for CA(N; t=3, k=20, v=4)
python -m ca.records families 3 3       # which method families hold the t=3, v=3 rows
python scripts/make_targets.py          # Phase 1 label classification and target list
```

## Data

`data/snapshot/colbourn_catalogue.csv` is a snapshot of the Colbourn tables from
[ca-tools](https://github.com/chrispbsmolen/ca-tools) (MIT). Source URL, commit, fetch date and
hash are in `data/snapshot/SOURCE.json`. Re-fetch and verify with:

```
python scripts/fetch_snapshot.py
```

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

## Data

`data/snapshot/colbourn_catalogue.csv` is a snapshot of the Colbourn tables from
[ca-tools](https://github.com/chrispbsmolen/ca-tools) (MIT). Source URL, commit, fetch date and
hash are in `data/snapshot/SOURCE.json`. Re-fetch and verify with:

```
python scripts/fetch_snapshot.py
```

"""records.py and the Source-label key."""

from __future__ import annotations

import csv
from pathlib import Path

import pytest

from ca import records
from ca.records import Entry, best_known, entries, family_summary, load, sources
from ca.sources import FAMILIES, classify, load_map, matching_rows, split_modifiers

ROOT = Path(__file__).resolve().parent.parent
SLICE = [(t, v) for t in (3, 4) for v in (3, 4, 5, 6)]


def test_every_N_in_catalogue_is_integral():
    with open(records.CATALOGUE, newline="", encoding="utf-8") as f:
        raw = [row["N"] for row in csv.DictReader(f)]
    assert len(raw) == 13641
    assert all(float(n).is_integer() for n in raw)


def test_loaded_N_are_ints():
    for rows in load().values():
        for e in rows:
            assert type(e.N) is int and type(e.k) is int


def _write(tmp_path, body):
    p = tmp_path / "cat.csv"
    p.write_text("t,v,k,N,Source\n" + body, encoding="utf-8")
    return p


def test_load_rejects_non_integral_N(tmp_path):
    with pytest.raises(ValueError, match="not integral"):
        load.__wrapped__(_write(tmp_path, "2,2,3,4.5,x\n"))


def test_load_rejects_broken_staircase(tmp_path):
    with pytest.raises(ValueError, match="staircase"):
        load.__wrapped__(_write(tmp_path, "2,2,3,6.0,x\n2,2,4,5.0,y\n"))


def test_best_known_examples():
    e = best_known(3, 20, 4)
    assert (e.N, e.k, e.source) == (127, 21, "Raaphorst-Moura-Stevens")  # 2q^3 - 1, q = 4
    assert best_known(3, 21, 4) == e  # k exactly on a row
    assert best_known(2, 3, 2).N == 4 and best_known(2, 4, 2).N == 5  # Kleitman-Spencer/Katona
    assert best_known(3, 3, 5) == Entry(3, 5, 3, 125, "trivial (all v^t tuples)")
    assert best_known(3, 10001, 3) is None  # beyond the table
    assert best_known(7, 10, 3) is None  # t not tabulated
    with pytest.raises(ValueError):
        best_known(3, 2, 3)


def test_best_known_matches_brute_force():
    for (t, v), rows in load().items():
        for k in {t + 1, rows[0].k, rows[len(rows) // 2].k, rows[len(rows) // 2].k + 1, rows[-1].k}:
            want = min((e for e in rows if e.k >= k), key=lambda e: e.N, default=None)
            assert best_known(t, k, v) == want


def test_sources_and_summary_count_rows():
    assert sum(sources(3, 3).values()) == len(entries(3, 3))
    assert sum(family_summary(3, 3).values()) == len(entries(3, 3))


def test_records_cli(capsys):
    assert records.main(["best", "3", "20", "4"]) == 0
    assert "127" in capsys.readouterr().out
    assert records.main(["best", "3", "10001", "3"]) == 1


# --- label key -----------------------------------------------------------------------------

def slice_labels():
    return {e.source for t, v in SLICE for e in entries(t, v)}


def test_slice_size_is_as_recorded():
    assert sum(len(entries(t, v)) for t, v in SLICE) == 918
    assert len(slice_labels()) == 254


def test_split_modifiers():
    assert split_modifiers("SCPHF Tabu Search (Walker-Colbourn) fuse postop NCK") == (
        "SCPHF Tabu Search (Walker-Colbourn)", 1, "NCK")
    assert split_modifiers("2-Restricted SCPHF RE (CL) fuse fuse") == ("2-Restricted SCPHF RE (CL)", 2, "")
    assert split_modifiers("IPOGF postop MPO (TJ-RC)") == ("IPOGF postop MPO (TJ-RC)", 0, "")


def test_every_slice_label_matches_exactly_one_key_row():
    for label in slice_labels():
        base, _, _ = split_modifiers(label)
        assert len(matching_rows(base)) == 1, label
        assert classify(label).family in FAMILIES


def test_every_key_row_is_used():
    """Keeps the key reviewable: no stale or speculative rows."""
    exact, regex = load_map()
    bases = {split_modifiers(label)[0] for label in slice_labels()}
    for pattern in exact:
        if pattern != "trivial (all v^t tuples)":
            assert pattern in bases, pattern
    for pat, row in regex:
        assert any(pat.search(b) for b in bases), row["pattern"]


def test_unclassified_rows_have_a_reason():
    exact, regex = load_map()
    for row in [*exact.values(), *(r for _, r in regex)]:
        assert row["confidence"] in {"stated", "probable", "unclassified"}
        assert (row["family"] == "unclassified") == (row["confidence"] == "unclassified")
        if row["family"] == "unclassified":
            assert row["notes"], row["pattern"]
        if row["confidence"] == "probable":
            assert row["notes"], row["pattern"]


def test_classify_examples():
    c = classify("Chateauneuf-Kreher doubling postop NCK")
    assert (c.family, c.year, c.postop) == ("recursive", 2002, "NCK")
    assert classify("Restricted CPHF Ext 10( 0, 9) WCS").family == "cphf"
    assert classify("Power CZ3-19.4-16.1-18.1").family == "recursive"
    c = classify("Cohen-Colbourn-Ling")
    assert (c.family, c.confidence) == ("hybrid", "probable")
    assert classify("something new").family == "unmapped"


def test_probable_alone_never_reaches_tier_a():
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    from make_targets import tier

    for label in slice_labels():
        c = classify(label)
        if c.confidence != "stated":
            assert tier(c) == "B", label
    assert tier(classify("Chateauneuf-Kreher doubling")) == "A"
    assert tier(classify("Density Cyclic (Colbourn)")) == "B"  # probable, 2014


def test_current_best_uses_smolen_where_better():
    from ca.records import best_known, current_best, smolen_best

    # v = 5, k = 32: snapshot 349 (Restricted CPHF), Smolen's table has 324 (VERIFIED)
    assert best_known(3, 32, 5).N == 349
    assert smolen_best(3, 32, 5).N == 324
    assert current_best(3, 32, 5).N == 324
    # where Smolen only repeats the snapshot, the snapshot entry is returned
    assert current_best(3, 22, 3).N == 66 and current_best(3, 22, 3) == best_known(3, 22, 3)

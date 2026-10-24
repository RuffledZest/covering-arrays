"""Verifier tests: positives, exhaustive negatives, don't-cares, format errors, and agreement
between our three verifiers and ca-tools on the shared set in tests/data/crosscheck."""

from __future__ import annotations

import csv
import random
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from ca.verify import WILD, ArrayFormatError, parse_array, read_array, verify, verify_reference
from ca.verify import cbackend

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "tests" / "data" / "crosscheck"
sys.path.insert(0, str(ROOT / "scripts"))
from make_test_arrays import bush_oa  # noqa: E402

CHECKERS = [verify, verify_reference]


def both(a, t, v):
    x, y = verify(a, t, v), verify_reference(a, t, v)
    assert (x.ok, x.gap_sets, x.missing_tuples, x.examples) == (
        y.ok, y.gap_sets, y.missing_tuples, y.examples)
    return x


@pytest.mark.parametrize("q,t", [(2, 2), (3, 2), (3, 3), (5, 2), (5, 3), (7, 3)])
def test_bush_oa_verifies(q, t):
    res = both(np.array(bush_oa(q, t)), t, q)
    assert res.ok and res.n == q**t and res.k == q + 1


def test_every_single_row_deletion_fails():
    oa = np.array(bush_oa(3, 2))
    for i in range(len(oa)):
        assert not both(np.delete(oa, i, axis=0), 2, 3).ok


def test_every_single_cell_change_fails():
    oa = np.array(bush_oa(3, 2))
    for r in range(oa.shape[0]):
        for c in range(oa.shape[1]):
            for s in range(3):
                if s != oa[r, c]:
                    bad = oa.copy()
                    bad[r, c] = s
                    assert not both(bad, 2, 3).ok


@pytest.mark.parametrize("q,t", [(3, 2), (5, 2), (5, 3)])
def test_overclaimed_strength_fails(q, t):
    res = both(np.array(bush_oa(q, t)), t + 1, q)
    assert not res.ok
    # N = q^t rows can show at most q^t of the q^(t+1) tuples on any t+1 columns
    assert res.gap_sets == res.column_sets


def test_overclaimed_v_fails():
    assert not both(np.array(bush_oa(3, 2)), 2, 4).ok


def test_dont_care_rules():
    oa = np.array(bush_oa(3, 2))
    assert both(np.vstack([oa, np.full((1, 4), WILD)]), 2, 3).ok
    holed = oa.copy()
    holed[4, 1] = WILD
    assert not both(holed, 2, 3).ok  # a don't-care never counts as covering
    # but a don't-care in a row whose tuples are covered elsewhere is harmless
    assert both(np.vstack([oa, oa[:1]]).copy(), 2, 3).ok
    dup = np.vstack([oa, oa[:1]])
    dup[0, 2] = WILD
    assert both(dup, 2, 3).ok


def test_result_details():
    a = np.array([[0, 0, 0, 0], [0, 1, 1, 1], [1, 0, 1, 1], [1, 1, 0, 1], [1, 1, 1, 0]])
    assert both(a, 2, 2).ok
    res = both(a[1:], 2, 2)
    assert res.gap_sets == 6 and res.missing_tuples == 6
    assert res.examples[0] == ((0, 1), (0, 0))


def test_batching_does_not_change_results():
    rng = np.random.default_rng(7)
    a = rng.integers(0, 3, size=(40, 9))
    a[rng.random(a.shape) < 0.05] = WILD
    big = verify(a, 3, 3)
    small = verify(a, 3, 3, max_cells=50)  # forces a batch of one column set
    assert (big.gap_sets, big.missing_tuples, big.examples) == (
        small.gap_sets, small.missing_tuples, small.examples)


def test_random_arrays_reference_matches_fast():
    rng = random.Random(1)
    for _ in range(300):
        t = rng.randint(1, 4)
        v = rng.randint(2, 4)
        k = rng.randint(t, 7)
        n = rng.randint(1, 3 * v**t)
        a = np.array([[rng.randrange(v) if rng.random() > 0.05 else WILD for _ in range(k)]
                      for _ in range(n)])
        both(a, t, v)


@pytest.mark.parametrize(
    "text,t,v",
    [
        ("", 2, 2),                      # empty
        ("0 1\n0 1 1\n", 2, 2),          # ragged
        ("0 1\n2 0\n", 2, 2),            # symbol outside 0..v-1
        ("0 a\n", 2, 2),                 # bad token
        ("0 1\n1 0\n", 3, 2),            # fewer columns than t
        ("0 1\n1 0\n", 2, 1),            # v < 2
        ("0 1\n-2 0\n", 2, 2),           # negative symbol
    ],
)
def test_format_errors(text, t, v):
    with pytest.raises(ArrayFormatError):
        verify(parse_array(text), t, v)


def test_parse_accepts_commas_and_dont_care_tokens():
    a = parse_array("0,1, *\n1 - NA\n x -1 0\n")
    assert a.tolist() == [[0, 1, WILD], [1, WILD, WILD], [WILD, WILD, 0]]


def test_out_of_range_symbol_cannot_stand_in_for_a_missing_tuple():
    # ca-tools' ca_verify.py reports VERIFIED here (docs/upstream-notes/ca-tools.md, item 1)
    path = ROOT / "docs" / "upstream-notes" / "ca-tools-examples" / "false_verify_0based.txt"
    with pytest.raises(ArrayFormatError):
        verify(read_array(path), 2, 2)
    assert run_cli(path, 2, 2) == 2


def test_no_one_based_autoshift():
    # ca-tools would shift 1..v to 0..v-1; we reject the symbol v instead.
    with pytest.raises(ArrayFormatError):
        verify(parse_array("1 1\n1 2\n2 1\n2 2\n"), 2, 2)


def run_cli(path, t, v):
    return subprocess.run([sys.executable, "-m", "ca.verify", str(path), str(t), str(v)],
                          capture_output=True, text=True, cwd=ROOT).returncode


def test_cli_exit_codes(tmp_path):
    good = tmp_path / "good.txt"
    good.write_text("0 0 0 0\n0 1 1 1\n1 0 1 1\n1 1 0 1\n1 1 1 0\n")
    assert run_cli(good, 2, 2) == 0
    assert run_cli(good, 3, 2) == 1
    assert run_cli(tmp_path / "missing.txt", 2, 2) == 2
    assert run_cli(good, 2, 1) == 2


# --- shared cross-check set -------------------------------------------------------------

def manifest():
    with open(DATA / "manifest.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def expected_code(m):
    return {"pass": 0, "fail": 1}.get(m["expected"])


@pytest.fixture(scope="module")
def ours():
    return {m["name"]: (0 if verify(read_array(DATA / f"{m['name']}.txt"), int(m["t"]), int(m["v"])).ok
                        else 1) for m in manifest()}


def test_crosscheck_set_matches_expectations(ours):
    rows = manifest()
    assert len(rows) >= 100
    assert any(ours[m["name"]] == 0 for m in rows) and any(ours[m["name"]] == 1 for m in rows)
    for m in rows:
        if expected_code(m) is not None:
            assert ours[m["name"]] == expected_code(m), m["name"]


def test_crosscheck_reference_agrees(ours):
    for m in manifest():
        a = read_array(DATA / f"{m['name']}.txt")
        assert (0 if verify_reference(a, int(m["t"]), int(m["v"])).ok else 1) == ours[m["name"]]


def test_crosscheck_catools_python_agrees(ours):
    script = ROOT / "third_party" / "ca-tools" / "ca_verify.py"
    for m in manifest():
        rc = subprocess.run([sys.executable, "-I", str(script), str(DATA / f"{m['name']}.txt"),
                             m["t"], m["v"]], capture_output=True).returncode
        assert rc == ours[m["name"]], m["name"]


needs_c = pytest.mark.skipif(not cbackend.available(), reason="C verifier not built (scripts/build_c.py)")


@needs_c
def test_crosscheck_our_c_agrees(ours, tmp_path):
    rows = manifest()
    codes = cbackend.check_many([(DATA / f"{m['name']}.txt", int(m["t"]), int(m["v"])) for m in rows],
                                tmp_path)
    assert {m["name"]: c for m, c in zip(rows, codes)} == ours


@needs_c
def test_c_single_file_and_errors(tmp_path):
    good = tmp_path / "good file.txt"  # space in the name on purpose
    good.write_text("0 0 0 0\n0 1 1 1\n1 0 1 1\n1 1 0 1\n1 1 1 0\n")
    assert cbackend.check_file(good, 2, 2)[0] == 0
    code, out = cbackend.check_file(good, 3, 2)
    assert code == 1 and "missing" in out
    bad = tmp_path / "bad.txt"
    bad.write_text("0 1\n2 0\n")
    assert cbackend.check_file(bad, 2, 2)[0] == 2

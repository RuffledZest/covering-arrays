"""Phase 2 constructions: each output is checked with our verifier; negative cases must fail."""

from __future__ import annotations

from itertools import permutations

import numpy as np
import pytest

from ca.constructions.bush import bush_oa
from ca.constructions.cphf import bush_cphf, det_batch, expand, rms_cphf, uncovered_sets
from ca.constructions.doubling import ck_double
from ca.constructions.fuse import WILD, fuse, fuse_times
from ca.constructions.rms import rms_array, trace_sequence
from ca.gf import GF, extension
from ca.provenance import compare_with_table
from ca.verify import verify


def rows_set(a):
    return sorted(map(tuple, np.asarray(a).tolist()))


# --- Bush ---------------------------------------------------------------------------------------

@pytest.mark.parametrize("q,t,k", [(2, 2, 3), (3, 2, 4), (4, 2, 5), (3, 3, 4), (4, 3, 6), (5, 3, 6),
                                   (8, 3, 10), (4, 4, 5), (5, 4, 6), (5, 5, 6)])
def test_bush_is_an_orthogonal_array(q, t, k):
    a = bush_oa(q, t)
    assert a.shape == (q**t, k)
    assert verify(a, t, q).ok
    # index 1: every t-tuple exactly once on the first t columns
    codes = (a[:, :t] * q ** np.arange(t)).sum(axis=1)
    assert len(set(codes.tolist())) == q**t


def test_bush_rejects_t_above_q():
    with pytest.raises(ValueError):
        bush_oa(3, 4)


def test_hyperoval_column_only_works_for_even_q():
    from itertools import product

    for q, ok in [(4, True), (8, True), (3, False), (5, False), (7, False)]:
        a = bush_oa(q, 3)[:, : q + 1]
        a1 = np.array([c[1] for c in product(range(q), repeat=3)])  # coefficient a_1 of each row
        assert verify(np.column_stack([a, a1]), 3, q).ok == ok, q


# --- fuse -----------------------------------------------------------------------------------

@pytest.mark.parametrize("q,t", [(3, 2), (4, 2), (5, 2), (4, 3), (5, 3), (7, 3), (5, 4)])
def test_fuse_gives_ca_with_two_fewer_rows(q, t):
    a = bush_oa(q, t)
    f = fuse(a, q)
    assert f.shape == (q**t - 2, a.shape[1])
    assert set(np.unique(f).tolist()) <= set(range(q - 1)) | {WILD}
    assert verify(f, t, q - 1).ok


def test_fuse_twice_and_dont_cares():
    f = fuse_times(bush_oa(8, 3), 8, 2)
    assert f.shape == (508, 10) and verify(f, 3, 6).ok


def test_fuse_on_rms_and_input_checks():
    f = fuse(rms_array(4), 4)
    assert f.shape == (125, 21) and verify(f, 3, 3).ok
    with pytest.raises(ValueError):
        fuse(np.array([[0, 1], [1, 0]]), 2)  # v must be >= 3
    with pytest.raises(ValueError):
        fuse(np.array([[0, 5], [1, 0]]), 3)  # symbol out of range


# --- doubling -------------------------------------------------------------------------------

@pytest.mark.parametrize("q", [3, 4, 5, 7])
def test_ck_doubling(q):
    k = q + 1
    d = ck_double(bush_oa(q, 3)[:, :k], bush_oa(q, 2)[:, :k], q)
    assert d.shape == (q**3 + (q - 1) * q**2, 2 * k)
    assert verify(d, 3, q).ok


def test_ck_doubling_needs_all_shifts():
    q = 5
    d3, d2 = bush_oa(q, 3), bush_oa(q, 2)
    full = ck_double(d3, d2, q)
    # dropping the block for any one shift s must lose coverage
    n3, n2 = q**3, q**2
    for s in range(1, q):
        start = n3 + (s - 1) * n2
        missing = np.delete(full, np.arange(start, start + n2), axis=0)
        assert not verify(missing, 3, q).ok, s
    with pytest.raises(ValueError):
        ck_double(d3, d2[:, :3], q)


# --- RMS ------------------------------------------------------------------------------------

@pytest.mark.parametrize("q", [2, 3, 4, 5, 7])
def test_rms(q):
    a = rms_array(q)
    assert a.shape == (2 * q**3 - 1, q * q + q + 1)
    assert verify(a, 3, q).ok


def test_rms_halves_alone_are_not_covering():
    q = 4
    a = rms_array(q)
    n = q**3 - 1
    zero = np.zeros((1, a.shape[1]), dtype=int)
    for half in (a[:n], a[n:2 * n]):  # M and M' each miss the triples collinear in them
        assert not verify(np.vstack([half, zero]), 3, q).ok


def test_trace_is_in_base_field_and_balanced():
    q = 5
    seq, alpha = trace_sequence(q)
    assert seq.max() < q
    # an m-sequence: each nonzero symbol q^2 times, zero q^2 - 1 times per period
    counts = np.bincount(seq, minlength=q)
    assert counts[0] == q * q - 1 and (counts[1:] == q * q).all()
    assert extension(q, 3).element_order(alpha) == q**3 - 1


# --- CPHF -----------------------------------------------------------------------------------

def test_det_batch_matches_definition():
    F = GF(7)
    rng = np.random.default_rng(3)
    mats = rng.integers(0, 7, size=(200, 3, 3))
    ref = np.array([int(round(np.linalg.det(m))) % 7 for m in mats])
    assert (det_batch(F, mats) == ref).all()
    G = GF(4)
    eye = np.eye(3, dtype=np.int64)[None]
    assert det_batch(G, eye)[0] == 1
    assert det_batch(G, np.array([[[1, 2, 3], [1, 2, 3], [0, 0, 1]]]))[0] == 0


@pytest.mark.parametrize("q", [3, 4, 5])
def test_rms_as_cphf_equals_direct_construction(q):
    H = rms_cphf(q)
    assert H.shape == (2, q * q + q + 1, 3)
    assert uncovered_sets(H, q) == []
    assert rows_set(expand(H, q)) == rows_set(rms_array(q))


@pytest.mark.parametrize("q,t", [(4, 3), (5, 3), (5, 4)])
def test_bush_as_one_row_cphf(q, t):
    assert uncovered_sets(bush_cphf(q, t), q) == []
    assert rows_set(expand(bush_cphf(q, t), q)) == rows_set(bush_oa(q, t))


def test_broken_cphf_is_caught_twice():
    q = 4
    H = rms_cphf(q).copy()
    H[1] = H[0]  # second row no longer helps: collinear triples of row 1 stay uncovered
    bad = uncovered_sets(H, q)
    assert bad
    a = expand(H, q)
    res = verify(a, 3, q)
    assert not res.ok and res.gap_sets == len(bad)


def test_sherwood_expansion_size():
    """A 2-row SCPHF for t = 3, q = 3 (power map m = 5 on GF(9)*, found in Phase 2)."""
    q = 3
    E = extension(q, 2)
    w = E.primitive
    pts = [E.power(w, j) for j in range(q * q - 1)]
    row1 = [(1, p % q, p // q) for p in pts]
    row2 = [(1, E.power(p, 5) % q, E.power(p, 5) // q) for p in pts]
    H = np.array([row1, row2])
    assert uncovered_sets(H, q) == []
    a = expand(H, q, sherwood=True)
    assert a.shape == (2 * (q**3 - q) + q, 8)
    assert verify(a, 3, q).ok
    with pytest.raises(ValueError):
        expand(np.array([[[0, 1, 2]] * 3]), q, sherwood=True)


# --- cyclotomy ------------------------------------------------------------------------------

def test_cyclotomic_vector_matches_report_example():
    from ca.constructions.cyclotomy import cyclotomic_vector

    assert cyclotomic_vector(5, 4).tolist() == [0, 0, 1, 3, 2]  # Groemping (2026) Sec. 6.1


@pytest.mark.parametrize("q,v,ctype,shape", [(37, 4, "4a", (152, 38)), (53, 4, "3a", (212, 54))])
def test_cyclotomy_table_rows(q, v, ctype, shape):
    from ca.constructions.cyclotomy import cyclotomy_ca

    a = cyclotomy_ca(q, v, ctype)
    assert a.shape == shape
    assert verify(a, 3, v).ok


def test_cyclotomy_q127_v6_type3_is_not_strength_3():
    """The table's CAN(3,128,6) <= 762 would be q = 127 type 3a; even type 3 (127 columns) fails."""
    from ca.constructions.cyclotomy import cyclotomy_ca

    assert not verify(cyclotomy_ca(127, 6, "3"), 3, 6).ok


# --- provenance comparison --------------------------------------------------------------

def test_compare_with_table_statuses():
    assert compare_with_table(3, 21, 4, 127)["status"].startswith("reproduced")
    assert compare_with_table(3, 20, 4, 127)["status"].startswith("matches N")
    assert compare_with_table(3, 21, 4, 130)["status"] == "above table by 3"
    assert compare_with_table(3, 21, 4, 120)["status"].startswith("BELOW TABLE")

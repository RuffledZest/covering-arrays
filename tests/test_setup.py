"""Phase 0 checks: the package imports, the snapshot is intact, and the verifier stays independent."""

from __future__ import annotations

import ast
import csv
import hashlib
import importlib
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT_DIR = ROOT / "data" / "snapshot"


@pytest.mark.parametrize(
    "module",
    ["ca", "ca.verify", "ca.gf", "ca.constructions", "ca.search", "ca.records"],
)
def test_package_imports(module):
    importlib.import_module(module)


def test_numpy_available():
    import numpy as np

    assert np.zeros((2, 3), dtype=np.int8).shape == (2, 3)


@pytest.fixture(scope="module")
def source_meta():
    return json.loads((SNAPSHOT_DIR / "SOURCE.json").read_text(encoding="utf-8"))


def test_snapshot_hash_matches_source(source_meta):
    data = (SNAPSHOT_DIR / source_meta["file"]).read_bytes()
    assert len(data) == source_meta["bytes"]
    assert hashlib.sha256(data).hexdigest() == source_meta["sha256"]


def test_snapshot_shape(source_meta):
    with open(SNAPSHOT_DIR / source_meta["file"], newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == source_meta["columns"]
        rows = list(reader)
    assert len(rows) == source_meta["rows"]
    assert {int(r["t"]) for r in rows} == {2, 3, 4, 5, 6}
    for r in rows:
        t, v, k, n = int(r["t"]), int(r["v"]), int(r["k"]), float(r["N"])
        assert n.is_integer()
        assert 2 <= v <= 25
        assert k >= t
        # Trivial lower bound N >= v^t must hold for every recorded entry.
        assert n >= v**t, r


def test_verifier_imports_nothing_else_from_ca():
    """docs/METHOD.md rule: ca/verify must not import construction or search code."""
    verify_dir = ROOT / "ca" / "verify"
    offenders = []
    for path in verify_dir.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                if node.level:  # relative import: only allowed inside ca.verify
                    if node.level > 1:
                        offenders.append((path.name, "." * node.level + (node.module or "")))
                    continue
                names = [node.module or ""]
            else:
                continue
            for name in names:
                if (name == "ca" or name.startswith("ca.")) and not name.startswith("ca.verify"):
                    offenders.append((path.name, name))
    assert not offenders, offenders

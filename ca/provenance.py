"""Save a constructed array with its provenance sidecar (docs/METHOD.md, working rules).

Each array goes to arrays/<name>.txt (one row per line, '*' for don't-cares) with arrays/<name>.json:
t, k, v, N, construction and parameters, references, git commit (and whether the tree was dirty),
seed, generation date, sha256 of the array file, both verifiers' results, and the best-known N from
the Nov 2024 snapshot with a comparison.

Verifiers: ours (ca.verify, numpy) and ca-tools' ca_verify (the C build if present, run natively or
through WSL, otherwise ca_verify.py in a separate isolated interpreter). Our C verifier is also run
when built. An array is only "verified" if ours and ca-tools both exit 0.

Arrays above 5 MB go to arrays/large/ (git-ignored); regenerate them with the script that made them.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

from ca.records import best_known
from ca.verify import WILD, cbackend, read_array, verify

ROOT = Path(__file__).resolve().parent.parent
ARRAYS = ROOT / "arrays"
CATOOLS_PY = ROOT / "third_party" / "ca-tools" / "ca_verify.py"
BUILD = ROOT / "build"
LARGE_BYTES = 5 * 1024 * 1024


def git_state() -> dict:
    def run(*args):
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()

    return {"commit": run("rev-parse", "HEAD"),
            "dirty": bool(run("status", "--porcelain", "--", "ca", "scripts", "data", "third_party"))}


def _sha256_file(path: Path) -> str | None:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


def array_text(a: np.ndarray) -> str:
    rows = (" ".join("*" if x == WILD else str(int(x)) for x in row) for row in a)
    return "\n".join(rows) + "\n"


def catools_check(path: Path, t: int, v: int) -> dict:
    native = BUILD / ("ca_verify-catools" + (".exe" if sys.platform == "win32" else ""))
    wsl_bin = BUILD / "ca_verify-catools-wsl"
    src = CATOOLS_PY.with_name("ca_verify.c")
    if native.exists():
        cmd, tool, binary = [str(native), str(path), str(t), str(v)], "ca-tools ca_verify.c (native)", native
    elif sys.platform == "win32" and wsl_bin.exists():
        cmd = ["wsl", "-e", cbackend.to_wsl_path(wsl_bin), cbackend.to_wsl_path(path), str(t), str(v)]
        tool, binary = "ca-tools ca_verify.c (WSL)", wsl_bin
    else:
        cmd, tool = [sys.executable, "-I", str(CATOOLS_PY), str(path), str(t), str(v)], "ca-tools ca_verify.py"
        binary, src = None, CATOOLS_PY
    proc = subprocess.run(cmd, capture_output=True, text=True)
    return {"tool": tool, "exit": proc.returncode, "output": proc.stdout.strip().splitlines()[:1],
            "source_sha256": _sha256_file(src), "binary_sha256": _sha256_file(binary) if binary else None}


def compare_with_table(t: int, k: int, v: int, n: int) -> dict:
    e = best_known(t, k, v)
    if e is None:
        return {"table_N": None, "status": "not tabulated"}
    out = {"table_N": e.N, "table_row_k": e.k, "table_source": e.source}
    if n == e.N:
        out["status"] = "reproduced (N and k match a table row)" if k == e.k else "matches N (table row has larger k)"
    elif n > e.N:
        out["status"] = f"above table by {n - e.N}"
    else:
        out["status"] = "BELOW TABLE - run novelty checks before any claim"
    return out


def save(a: np.ndarray, t: int, v: int, *, name: str, construction: str, params: dict,
         references: list[str], seed: int | None = None, claim_status: str | None = None) -> dict:
    """``claim_status`` records the docs/METHOD.md §5 category when it is already known (e.g. "matched: ...
    after a novelty check"). It sits next to the automatic snapshot comparison, which only looks at
    the Nov 2024 snapshot."""
    a = np.asarray(a, dtype=np.int64)
    n, k = a.shape
    text = array_text(a)
    big = len(text.encode()) > LARGE_BYTES
    folder = ARRAYS / "large" if big else ARRAYS
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}.txt"
    path.write_text(text, encoding="utf-8", newline="\n")

    ours = verify(read_array(path), t, v)  # check what was written, not the in-memory array
    record = {
        "name": name,
        "t": t, "k": k, "v": v, "N": n,
        "construction": construction,
        "params": params,
        "references": references,
        "seed": seed,
        "git": git_state(),
        "generated": dt.date.today().isoformat(),
        "file": str(path.relative_to(ROOT)).replace("\\", "/"),
        "sha256": hashlib.sha256(text.encode()).hexdigest(),
        "dont_cares": int((a == WILD).sum()),
        "verifiers": {
            "ours (ca.verify numpy)": {"exit": 0 if ours.ok else 1, "summary": ours.summary().splitlines()[0]},
            "ca-tools": catools_check(path, t, v),
        },
        "snapshot": compare_with_table(t, k, v, n),
    }
    if claim_status:
        record["claim_status"] = claim_status
    if cbackend.available():
        code, out = cbackend.check_file(path, t, v)
        record["verifiers"]["ours (ca_check.c)"] = {"exit": code}
    codes = {r["exit"] for r in record["verifiers"].values()}
    record["verified"] = codes == {0}
    (folder / f"{name}.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return record

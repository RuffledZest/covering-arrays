"""Run every verifier on the shared test set and record whether they agree.

Verifiers:
    ours-ref      ca.verify.verify_reference (plain Python)
    ours-numpy    ca.verify.verify
    ours-c        build/ca_check  (skipped if not built)
    catools-py    third_party/ca-tools/ca_verify.py, run in a separate isolated interpreter
    catools-c     build/ca_verify-catools  (skipped if not built)

Writes docs/phase-1/crosscheck.csv and prints a summary. Exit 0 iff all available verifiers
agree on every array and match every stated expectation.

Usage: python scripts/crosscheck.py
"""

from __future__ import annotations

import csv
import shlex
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ca.verify import cbackend  # noqa: E402
from ca.verify import read_array, verify, verify_reference  # noqa: E402

DATA = ROOT / "tests" / "data" / "crosscheck"
CATOOLS_PY = ROOT / "third_party" / "ca-tools" / "ca_verify.py"
BUILD = ROOT / "build"
OUT = ROOT / "docs" / "phase-1" / "crosscheck.csv"


def catools_c(items: list[tuple[Path, int, int]]) -> list[int] | None:
    native = BUILD / ("ca_verify-catools" + (".exe" if sys.platform == "win32" else ""))
    wsl_bin = BUILD / "ca_verify-catools-wsl"
    if native.exists():
        return [
            subprocess.run([str(native), str(p), str(t), str(v), "1"], capture_output=True).returncode
            for p, t, v in items
        ]
    if sys.platform == "win32" and wsl_bin.exists():
        # one WSL start for the whole batch; the script prints one exit code per line
        lines = [f"{shlex.quote(cbackend.to_wsl_path(wsl_bin))} {shlex.quote(cbackend.to_wsl_path(p))} "
                 f"{t} {v} 1 >/dev/null 2>&1; echo $?" for p, t, v in items]
        with tempfile.NamedTemporaryFile("w", suffix=".sh", delete=False, newline="\n") as f:
            f.write("\n".join(lines) + "\n")
            script = Path(f.name)
        try:
            proc = subprocess.run(["wsl", "-e", "sh", cbackend.to_wsl_path(script)],
                                  capture_output=True, text=True, check=True)
        finally:
            script.unlink()
        return [int(x) for x in proc.stdout.split()]
    return None


def main() -> int:
    with open(DATA / "manifest.csv", newline="", encoding="utf-8") as f:
        manifest = list(csv.DictReader(f))
    items = [(DATA / f"{m['name']}.txt", int(m["t"]), int(m["v"])) for m in manifest]

    results: dict[str, list[int]] = {}
    timing: dict[str, float] = {}

    for name, fn in [("ours-ref", verify_reference), ("ours-numpy", verify)]:
        t0 = time.perf_counter()
        results[name] = [0 if fn(read_array(p), t, v).ok else 1 for p, t, v in items]
        timing[name] = time.perf_counter() - t0

    if cbackend.available():
        t0 = time.perf_counter()
        with tempfile.TemporaryDirectory() as tmp:
            results["ours-c"] = cbackend.check_many(items, tmp)
        timing["ours-c"] = time.perf_counter() - t0

    t0 = time.perf_counter()
    results["catools-py"] = [
        subprocess.run([sys.executable, "-I", str(CATOOLS_PY), str(p), str(t), str(v)],
                       capture_output=True).returncode
        for p, t, v in items
    ]
    timing["catools-py"] = time.perf_counter() - t0

    t0 = time.perf_counter()
    cc = catools_c(items)
    if cc is not None:
        results["catools-c"] = cc
        timing["catools-c"] = time.perf_counter() - t0

    names = list(results)
    disagreements, expectation_misses = [], []
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "t", "v", "kind", "expected", *names, "agree"])
        for i, m in enumerate(manifest):
            codes = [results[n][i] for n in names]
            agree = len(set(codes)) == 1
            if not agree:
                disagreements.append((m["name"], dict(zip(names, codes))))
            if m["expected"] != "?" and codes[1] != (0 if m["expected"] == "pass" else 1):
                expectation_misses.append(m["name"])
            w.writerow([m["name"], m["t"], m["v"], m["kind"], m["expected"], *codes, int(agree)])

    passing = sum(1 for c in results["ours-numpy"] if c == 0)
    print(f"{len(items)} arrays ({passing} covering, {len(items) - passing} with gaps)")
    print("verifiers: " + ", ".join(f"{n} ({timing[n]:.1f}s)" for n in names))
    for name, codes in disagreements:
        print(f"DISAGREE {name}: {codes}")
    for name in expectation_misses:
        print(f"UNEXPECTED {name}")
    print(f"disagreements: {len(disagreements)}; expectation misses: {len(expectation_misses)}")
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0 if not disagreements and not expectation_misses else 1


if __name__ == "__main__":
    sys.exit(main())

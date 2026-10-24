"""Run the C verifier (ca_check) from Python.

The binary is built by ``scripts/build_c.py`` into ``build/``. On Windows without a native
compiler it is a Linux binary built inside WSL; it is then run through ``wsl`` with paths
translated to /mnt/<drive>/... form.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

BUILD_DIR = Path(__file__).resolve().parents[2] / "build"


def _candidates() -> list[tuple[Path, bool]]:
    """(binary, runs_in_wsl) pairs in order of preference."""
    out = []
    if sys.platform == "win32":
        out.append((BUILD_DIR / "ca_check.exe", False))
        out.append((BUILD_DIR / "ca_check-wsl", True))
    else:
        out.append((BUILD_DIR / "ca_check", False))
    return out


def find_binary() -> tuple[Path, bool] | None:
    for path, wsl in _candidates():
        if path.exists():
            return path, wsl
    return None


def available() -> bool:
    return find_binary() is not None


def to_wsl_path(p: str | Path) -> str:
    p = Path(p).resolve()
    drive = p.drive.rstrip(":").lower()
    rest = p.as_posix()[len(p.drive):]
    return f"/mnt/{drive}{rest}"


def _command(args: list[str]) -> list[str]:
    found = find_binary()
    if found is None:
        raise FileNotFoundError("C verifier not built; run: python scripts/build_c.py")
    binary, wsl = found
    if wsl:
        return ["wsl", "-e", to_wsl_path(binary), *args]
    return [str(binary), *args]


def _arg_path(p: str | Path) -> str:
    found = find_binary()
    return to_wsl_path(p) if found and found[1] else str(Path(p).resolve())


def check_file(path: str | Path, t: int, v: int) -> tuple[int, str]:
    """Return (exit code, stdout) for one array file."""
    proc = subprocess.run(
        _command([_arg_path(path), str(t), str(v)]), capture_output=True, text=True, check=False
    )
    return proc.returncode, proc.stdout


def check_many(items: list[tuple[str | Path, int, int]], workdir: str | Path) -> list[int]:
    """Check many arrays with one process start (one WSL start on Windows)."""
    manifest = Path(workdir) / "ca_check_manifest.txt"
    manifest.write_text(
        "".join(f"{t} {v} {_arg_path(p)}\n" for p, t, v in items), encoding="utf-8", newline="\n"
    )
    proc = subprocess.run(
        _command(["--manifest", _arg_path(manifest)]), capture_output=True, text=True, check=True
    )
    codes = [int(line.rsplit("\t", 1)[1]) for line in proc.stdout.splitlines() if line.strip()]
    if len(codes) != len(items):
        raise RuntimeError(f"expected {len(items)} results, got {len(codes)}: {proc.stdout!r}")
    return codes


if __name__ == "__main__":  # pragma: no cover
    code, out = check_file(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
    sys.stdout.write(out)
    sys.exit(code)

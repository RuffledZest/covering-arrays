"""Run the exhaustive one-starter cyclic kernel (ca/search/cyclic_starter.c, built by scripts/build_c.py).

Looks for, in order: build/cyclic_starter(.exe) (native build), build/cyclic_starter-wsl (Linux binary run
through `wsl` on Windows). `run` returns the solution count and the first starters printed.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
BUILD = ROOT / "build"


def find() -> list[str] | None:
    native = BUILD / ("cyclic_starter.exe" if sys.platform == "win32" else "cyclic_starter")
    if native.exists():
        return [str(native)]
    wsl = BUILD / "cyclic_starter-wsl"
    if wsl.exists() and sys.platform == "win32":
        from ca.verify.cbackend import to_wsl_path

        return ["wsl", "-e", to_wsl_path(wsl)]
    return None


def run(variant: str, n: int, max_print: int = 5) -> tuple[int, list[str]]:
    cmd = find()
    if cmd is None:
        raise FileNotFoundError("cyclic_starter kernel not built; run python scripts/build_c.py")
    out = subprocess.run([*cmd, variant, str(n), str(max_print)], capture_output=True, text=True,
                         check=True).stdout.split()
    count = int(out[out.index("count") + 1])
    return count, [out[i + 1] for i, tok in enumerate(out) if tok == "found"]

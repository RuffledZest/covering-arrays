"""Build the C verifier (ours) and, for cross-checking, ca-tools' ca_verify.c.

Tries, in order: a native compiler on PATH (cc, gcc, clang, or MSVC cl), then on Windows a gcc
inside WSL. Outputs go to build/:

    build/ca_check(.exe)        ours, native
    build/ca_check-wsl          ours, Linux binary run through `wsl` (Windows fallback)
    build/ca_verify-catools*    ca-tools' verifier, same naming
    build/cyclic_starter*       Phase 4 exhaustive cyclic-starter kernel, same naming

If nothing is found the pure-Python verifier still works; tests for the C path are skipped.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
SOURCES = {
    "ca_check": (ROOT / "ca" / "verify" / "ca_check.c", []),
    "ca_verify-catools": (ROOT / "third_party" / "ca-tools" / "ca_verify.c", ["-pthread"]),
    "cyclic_starter": (ROOT / "ca" / "search" / "cyclic_starter.c", []),
}


def to_wsl(p: Path) -> str:
    p = p.resolve()
    return f"/mnt/{p.drive.rstrip(':').lower()}{p.as_posix()[len(p.drive):]}"


def native_compiler() -> list[str] | None:
    for cc in ("cc", "gcc", "clang"):
        if shutil.which(cc):
            return [cc]
    if shutil.which("cl"):
        return ["cl"]
    return None


def wsl_has_gcc() -> bool:
    if sys.platform != "win32" or not shutil.which("wsl"):
        return False
    proc = subprocess.run(["wsl", "-e", "sh", "-c", "command -v gcc"], capture_output=True)
    return proc.returncode == 0


def main() -> int:
    BUILD.mkdir(exist_ok=True)
    cc = native_compiler()
    use_wsl = cc is None and wsl_has_gcc()
    if cc is None and not use_wsl:
        print("no C compiler found (native or WSL); the pure-Python verifier still works.")
        return 1
    for name, (src, extra) in SOURCES.items():
        if cc and cc[0] == "cl":
            if extra:  # ca-tools' verifier needs pthreads; skip under MSVC
                print(f"skip {name}: needs pthreads")
                continue
            out = BUILD / f"{name}.exe"
            cmd = ["cl", "/O2", "/nologo", str(src), f"/Fe:{out}", f"/Fo:{BUILD}\\"]
        elif cc:
            out = BUILD / (name + (".exe" if sys.platform == "win32" else ""))
            cmd = [*cc, "-O2", "-std=c99", *extra, "-o", str(out), str(src)]
        else:
            out = BUILD / f"{name}-wsl"
            cmd = ["wsl", "-e", "gcc", "-O2", "-std=gnu99", *extra, "-o", to_wsl(out), to_wsl(src)]
        print(" ".join(cmd))
        subprocess.run(cmd, check=True)
        print(f"built {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

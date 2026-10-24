"""Re-fetch the pinned Colbourn catalogue snapshot and check it against SOURCE.json.

Usage:
    python scripts/fetch_snapshot.py           # download and verify
    python scripts/fetch_snapshot.py --check   # only verify the local file
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

SNAPSHOT_DIR = Path(__file__).resolve().parent.parent / "data" / "snapshot"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the local file only")
    args = parser.parse_args()

    meta = json.loads((SNAPSHOT_DIR / "SOURCE.json").read_text(encoding="utf-8"))
    target = SNAPSHOT_DIR / meta["file"]

    if not args.check:
        with urllib.request.urlopen(meta["source_url"], timeout=60) as resp:
            data = resp.read()
        digest = hashlib.sha256(data).hexdigest()
        if digest != meta["sha256"]:
            print(f"hash mismatch: got {digest}, expected {meta['sha256']}", file=sys.stderr)
            return 1
        target.write_bytes(data)

    digest = sha256(target)
    if digest != meta["sha256"]:
        print(f"local file hash {digest} does not match {meta['sha256']}", file=sys.stderr)
        return 1
    print(f"ok: {target.name} sha256={digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

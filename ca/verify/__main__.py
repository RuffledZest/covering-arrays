"""Command line: python -m ca.verify FILE t v [--reference]

Exit status matches ca-tools: 0 = verified, 1 = gaps found, 2 = error.
"""

from __future__ import annotations

import argparse
import sys

from .core import ArrayFormatError, read_array, verify, verify_reference


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m ca.verify", description=__doc__)
    parser.add_argument("file")
    parser.add_argument("t", type=int)
    parser.add_argument("v", type=int)
    parser.add_argument("--reference", action="store_true", help="use the slow set-based checker")
    args = parser.parse_args(argv)
    try:
        a = read_array(args.file)
        res = (verify_reference if args.reference else verify)(a, args.t, args.v)
    except (OSError, ArrayFormatError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    print(res.summary())
    return 0 if res.ok else 1


if __name__ == "__main__":
    sys.exit(main())

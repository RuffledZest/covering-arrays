"""Independent covering-array verifier.

Rule: nothing in this package may import from other parts of `ca`.
"""

from .core import WILD, ArrayFormatError, Result, parse_array, read_array, verify, verify_reference

__all__ = [
    "WILD",
    "ArrayFormatError",
    "Result",
    "parse_array",
    "read_array",
    "verify",
    "verify_reference",
]

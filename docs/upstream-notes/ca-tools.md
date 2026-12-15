# Notes on ca-tools' verifier, for possible upstream reporting

**Status: internal notes only. Nothing has been reported or sent. The owner decides whether and how to
contact the ca-tools maintainer.**

Upstream: https://github.com/chrispbsmolen/ca-tools at commit `563a2b42f6038349b3cf350d7e81dd08e5ab33d0`
(fetched 2026-10-24), files `ca_verify.py` and `ca_verify.c`. Reproducer files are in
`docs/upstream-notes/ca-tools-examples/`. Every run below is `FILE t v` with t = 2.

## 1. `ca_verify.py` can report VERIFIED for a non-covering array (out-of-range symbols)

`verify()` counts the distinct t-tuples seen on each column set and compares the count with v^t
(`miss = vt - len(seen)`). It never checks that the symbols are in 0..v−1. A tuple containing an
out-of-range symbol therefore counts towards the total and can hide a missing tuple.

`false_verify_0based.txt`, claimed as t = 2, v = 2:

```
0 0
0 1
1 0
2 2
```

The tuple (1, 1) is missing, so this is not a CA(4; 2, 2, 2).

| verifier | exit | output |
| --- | ---: | --- |
| ca-tools `ca_verify.py` | **0** | `VERIFIED: CA(N=4; t=2, k=2, v=2)` |
| ca-tools `ca_verify.c` | 2 | `symbols out of range for v=2 (saw 0..2)` |
| ours (`python -m ca.verify`) | 2 | `symbol 2 at row 3, column 0 is outside 0..1` |

A related symptom is in `extra_symbol_0based.txt`: a complete binary CA plus a row `2 2`. Here
`ca_verify.py` reports `NOT A COVERING ARRAY ... (-1 missing tuples total)`, a negative count, where
the C version reports an error.

*Impact:* only files with symbols outside the claimed range are affected. The C verifier, the
caverify R package (not tested here) and the table's submission workflow (which, per the README,
uses `ca_verify`; not checked which build) may not be affected. A one-line range check in
`read_array` or `verify` would close it.

## 2. Python and C disagree on when to shift 1-based symbols

Both verifiers accept 1-based files and shift them to 0-based, but under different conditions:

- `ca_verify.py`: shifts whenever the smallest concrete symbol is 1 (`if min(vals) == 1`).
- `ca_verify.c`: shifts only when the symbols span exactly 1..v (`minv == 1 && maxv == V`).
  Otherwise it range-checks and errors.

Consequences seen with the reproducers (t = 2):

| file | v | py | C | ours |
| --- | ---: | ---: | ---: | ---: |
| `one_based_binary.txt` (1/2 coded binary CA) | 2 | 0 | 0 | 2 (symbol 2 out of range: we do not shift) |
| `one_based_extra_symbol.txt` (same plus row `3 3`) | 2 | 1 | 2 | 2 |
| `extra_symbol_0based.txt` | 2 | 1 (negative count) | 2 | 2 |

The auto-shift also makes a file's meaning depend on its contents. An array intended as 0-based that
happens never to use symbol 0 is silently reread as 1-based by the Python version.

*Our choice* (documented in `ca/verify/core.py`): no auto-shift. Symbols must already be 0..v−1, and
anything else is an input error (exit 2).

## 3. Smaller points

- `ca_verify.c` stores symbols as `int8_t` and does not check v ≤ 127. Larger v would overflow. Ours
  rejects v > 127 in C, and the Python verifier has no limit.
- `ca_verify.py` is documented as having "same semantics" as the C version. Items 1 and 2 are where
  they differ.

## How this affects our own pipeline

docs/METHOD.md requires every array to pass ca-tools' verifier as well as ours. `ca.provenance` uses the
**C build** of ca-tools when available (on this machine through WSL) and falls back to the Python
version only if no C build exists. Our own verifier rejects out-of-range symbols first, and every
saved array records which ca-tools build checked it. So item 1 cannot let a bad array through our
pipeline, but it would matter for anyone relying on `ca_verify.py` alone.

A suggested upstream fix, if the owner wants to send one: in `ca_verify.py`, after reading, reject any
concrete symbol outside 0..v−1 (exit 2), and align the 1-based shift rule with the C version.

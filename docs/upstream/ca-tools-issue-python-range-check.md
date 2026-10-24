<!--
DRAFT, NOT POSTED. Target: https://github.com/chrispbsmolen/ca-tools/issues
Checked against ca-tools commit 563a2b4 (owner confirmed independently that the bug is still present there).
Re-checked 2026-10-25: ca-tools HEAD is now 55fd905, but ca_verify.py is unchanged since 50b439f
(2026-10-20), so the bug is still present. There are no existing issues about it (the repo's only issue
is a closed submission).
Posting is the owner's decision.
-->

**Title:** `ca_verify.py` reports VERIFIED when an out-of-range symbol replaces a missing tuple

Hi, and thanks for ca-tools. We use `ca_verify` as an independent check on our own arrays.

We noticed that `ca_verify.py` doesn't range-check symbols. It compares the number of distinct tuples
seen on a column set with v^t, so a tuple containing a symbol ≥ v can make up for a missing one.

**Reproducer** (`bad.txt`, t = 2, v = 2; the tuple (1, 1) is missing):

```
0 0
0 1
1 0
2 2
```

```
$ python ca_verify.py bad.txt 2 2
VERIFIED: CA(N=4; t=2, k=2, v=2)
$ echo $?
0

$ ./ca_verify bad.txt 2 2
symbols out of range for v=2 (saw 0..2)
$ echo $?
2
```

The C version handles this correctly. A related symptom: a complete binary CA plus an extra row `2 2`
gets `NOT A COVERING ARRAY ... (-1 missing tuples total)` from the Python version.

**Suggested fix:** reject out-of-range symbols after reading, as `ca_verify.c` does, for example
in `main()` after the (optional) 1-based shift:

```python
bad = [x for r in rows for x in r if x != WILD and not 0 <= x < v]
if bad:
    print(f"symbols out of range for v={v} (saw {min(bad)}..{max(bad)})", file=sys.stderr)
    return 2
```

With this patch, the file above exits 2, a valid CA still verifies, and 1-based input still works,
since the check runs after the shift. We tried this on a local copy only.

It might also be worth aligning the 1-based auto-shift rule with the C version. Python shifts whenever
the smallest symbol is 1, while C shifts only when the symbols span exactly 1..v.

Happy to send a PR if that's useful.

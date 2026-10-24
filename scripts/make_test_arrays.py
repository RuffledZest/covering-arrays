"""Generate the shared cross-check test set in tests/data/crosscheck/ (deterministic).

Each array goes to <name>.txt and gets a line in manifest.csv:
    name, t, v, expected, kind
expected is "pass" or "fail" where it follows from the construction, "?" where only the
verifiers decide (random arrays, fused arrays).

The constructions here are deliberately self-contained (prime q only, plain integer arithmetic)
so the test data does not depend on any code under ca/.
"""

from __future__ import annotations

import csv
import random
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "tests" / "data" / "crosscheck"
SEED = 20261024
WILD = "*"


def bush_oa(q: int, t: int) -> list[list[int]]:
    """OA(q^t; t, q+1, q), q prime, t <= q: rows are polynomials of degree < t over Z_q,
    columns are evaluation at each x in Z_q plus the 'point at infinity' (leading coefficient)."""
    rows = []
    for coeffs in product(range(q), repeat=t):  # coeffs[i] multiplies x^i
        row = [sum(c * pow(x, i, q) for i, c in enumerate(coeffs)) % q for x in range(q)]
        row.append(coeffs[-1])
        rows.append(row)
    return rows


def fuse(rows: list[list[int]], v: int) -> list[list]:
    """CKRS (2010) Lemma 3.1 fuse, as described in Groemping (2026) Sec. 5.1: v -> v-1 symbols,
    two fewer rows. Entries freed in the second row's 'top symbol' columns become don't-cares."""
    top = v - 1
    rows = [list(r) for r in rows]
    for c in range(len(rows[0])):  # recode so row 0 shows the top symbol everywhere
        s = rows[0][c]
        if s != top:
            for r in rows:
                r[c] = top if r[c] == s else (s if r[c] == top else r[c])
    rows = rows[1:]
    second = rows[0]
    out = []
    for r in rows[1:]:
        new = []
        for c, x in enumerate(r):
            if x != top:
                new.append(x)
            elif second[c] == top:
                new.append(WILD)
            else:
                new.append(second[c])
        out.append(new)
    return out


def write(name: str, rows: list[list], t: int, v: int, expected: str, kind: str, manifest: list):
    text = "\n".join(" ".join(str(x) for x in r) for r in rows) + "\n"
    (OUT / f"{name}.txt").write_text(text, encoding="utf-8", newline="\n")
    manifest.append((name, t, v, expected, kind))


def main() -> None:
    rng = random.Random(SEED)
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.txt"):
        old.unlink()
    manifest: list[tuple] = []

    # A classic non-OA covering array, CA(5; 2, 4, 2).
    write("ca5_2_4_2", [[0, 0, 0, 0], [0, 1, 1, 1], [1, 0, 1, 1], [1, 1, 0, 1], [1, 1, 1, 0]],
          2, 2, "pass", "known", manifest)

    for q, t in [(2, 2), (3, 2), (3, 3), (5, 2), (5, 3), (5, 4), (7, 2), (7, 3), (11, 3)]:
        oa = bush_oa(q, t)
        base = f"oa_q{q}_t{t}"
        write(base, oa, t, q, "pass", "orthogonal array", manifest)
        if q + 1 > t:
            write(f"{base}_overclaim", oa, t + 1, q, "fail", "over-claimed t", manifest)
        i = rng.randrange(len(oa))
        write(f"{base}_droprow", oa[:i] + oa[i + 1:], t, q, "fail", "row removed", manifest)
        changed = [list(r) for r in oa]
        r, c = rng.randrange(len(oa)), rng.randrange(q + 1)
        changed[r][c] = (changed[r][c] + 1 + rng.randrange(q - 1)) % q if q > 2 else 1 - changed[r][c]
        write(f"{base}_cell", changed, t, q, "fail", "cell changed", manifest)
        if q <= 7:
            write(f"{base}_wildrow", oa + [[WILD] * (q + 1)], t, q, "pass", "extra don't-care row", manifest)
            wild = [list(r) for r in oa]
            wild[rng.randrange(len(oa))][rng.randrange(q + 1)] = WILD
            write(f"{base}_wildcell", wild, t, q, "fail", "needed cell made don't-care", manifest)

    # Fused Bush OAs: CA(q^2 - 2; 2, q+1, q-1) per CKRS Lemma 3.1 (outcome left to the verifiers).
    for q in (3, 5, 7, 11):
        write(f"fuse_q{q}_t2", fuse(bush_oa(q, 2), q), 2, q - 1, "?", "fused OA", manifest)

    # Random arrays around the lower bound: mostly gaps, some covering.
    for i in range(60):
        t = rng.choice([2, 2, 3, 3, 4])
        v = rng.choice([2, 3] if t == 4 else [2, 3, 4])
        k = rng.randint(t + 1, 9)
        # even i: near the lower bound (gaps expected); odd i: generous N (often covering)
        n = int(v**t * (rng.uniform(1.0, 3.0) if i % 2 == 0 else rng.uniform(5.0, 10.0)))
        rows = [[rng.randrange(v) for _ in range(k)] for _ in range(n)]
        write(f"rand{i:02d}_t{t}_v{v}_k{k}_n{n}", rows, t, v, "?", "random", manifest)

    # Larger timing case: random strength-3 array, ternary, 40 columns.
    rows = [[rng.randrange(3) for _ in range(40)] for _ in range(120)]
    write("big_rand_t3_v3_k40", rows, 3, 3, "?", "random (timing)", manifest)

    with open(OUT / "manifest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "t", "v", "expected", "kind"])
        w.writerows(manifest)
    print(f"wrote {len(manifest)} arrays to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

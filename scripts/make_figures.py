"""Generate the README figures (SVG) from the repo's own data and code.

    python scripts/make_figures.py

Writes docs/figures/*.svg. Needs only numpy and this package; deterministic (fixed seed).
Data sources: the Nov 2024 Colbourn-table snapshot (data/snapshot/colbourn_catalogue.csv, via ca.records),
the saved array arrays/cyclic_starter_B_n20.txt, and a seeded simulation of random tests.
"""
from __future__ import annotations

from itertools import combinations
from pathlib import Path

import numpy as np

from ca import records
from ca.constructions.bush import bush_oa
from ca.verify.core import read_array, verify

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "figures"
SEED = 2026

# Reference palette (validated categorical slots 1-3, light surface) and text inks.
SURFACE, INK, INK2, GRID = "#ffffff", "#191919", "#666666", "#e6e6e6"
SYM = ["#257de0", "#f47230", "#00b894"]          # symbol 0, 1, 2
BLUE, ORANGE = SYM[0], SYM[1]
FONT = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"


def svg(w: int, h: int, body: list[str], title: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'font-family="{FONT}" role="img" aria-label="{title}">\n<title>{title}</title>\n'
            f'<rect width="{w}" height="{h}" fill="{SURFACE}" rx="8"/>\n' + "\n".join(body) + "\n</svg>\n")


def text(x, y, s, size=13, fill=INK, anchor="start", weight="normal", extra=""):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}" {extra}>{s}</text>')


# ---------------------------------------------------------------- 1. what a covering array is
def fig_what_is() -> str:
    a = bush_oa(3, 2)                      # OA(9; 2, 4, 3) = CA(9; 2, 4, 3)
    assert a.shape == (9, 4) and verify(a, 2, 3).ok
    names = ["Browser", "OS", "Network", "Language"]
    hi = (1, 3)                            # highlighted pair of columns
    cw, ch, x0, y0 = 78, 30, 60, 104
    b = [text(24, 34, "A covering array: every pair of settings, every combination, at least once", 17, weight="600"),
         text(24, 58, "4 settings with 3 options each. Testing all combinations takes 3⁴ = 81 tests; "
                      "this array covers every pair in 9.", 13, INK2)]
    for j, n in enumerate(names):
        b.append(text(x0 + j * cw + cw / 2, y0 - 10, n, 12, INK if j in hi else INK2, "middle",
                      "600" if j in hi else "normal"))
    for i in range(9):
        b.append(text(x0 - 12, y0 + i * ch + ch / 2 + 4, f"test {i + 1}", 11, INK2, "end"))
        for j in range(4):
            s = int(a[i, j])
            b.append(f'<rect x="{x0 + j * cw + 2}" y="{y0 + i * ch + 2}" width="{cw - 4}" height="{ch - 4}" '
                     f'rx="4" fill="{SYM[s]}" opacity="{1 if j in hi else 0.35}"/>')
            b.append(text(x0 + j * cw + cw / 2, y0 + i * ch + ch / 2 + 5, str(s), 14, "#ffffff", "middle", "600"))
    for j in hi:
        b.append(f'<rect x="{x0 + j * cw}" y="{y0 - 1}" width="{cw}" height="{9 * ch + 2}" rx="6" '
                 f'fill="none" stroke="{INK}" stroke-width="2"/>')
    # Right panel: the 9 value pairs of the highlighted columns and where each one appears.
    px, py, pc = 470, y0 + 18, 62
    b.append(text(px + 1.5 * pc, py - 34, f"Pairs for {names[hi[0]]} × {names[hi[1]]}", 13, INK, "middle", "600"))
    b.append(text(px + 1.5 * pc, py - 18, f"(row label = {names[hi[0]]}, column label = {names[hi[1]]})", 11, INK2, "middle"))
    for r in range(3):
        b.append(text(px - 10, py + r * pc + pc / 2 + 4, str(r), 13, INK2, "end"))
        b.append(text(px + r * pc + pc / 2, py + 3 * pc + 18, str(r), 13, INK2, "middle"))
        for c in range(3):
            rows = [i + 1 for i in range(9) if a[i, hi[0]] == r and a[i, hi[1]] == c]
            b.append(f'<rect x="{px + c * pc + 2}" y="{py + r * pc + 2}" width="{pc - 4}" height="{pc - 4}" rx="6" '
                     f'fill="#f3f6fb" stroke="{GRID}"/>')
            b.append(text(px + c * pc + pc / 2, py + r * pc + pc / 2 - 2, "✓", 18, BLUE, "middle", "600"))
            b.append(text(px + c * pc + pc / 2, py + r * pc + pc / 2 + 16, "test " + ",".join(map(str, rows)), 10,
                          INK2, "middle"))
    b.append(text(px + 1.5 * pc, py + 3 * pc + 44, "All 9 pairs appear. The same holds for", 12, INK2, "middle"))
    b.append(text(px + 1.5 * pc, py + 3 * pc + 60, "every one of the 6 pairs of settings.", 12, INK2, "middle"))
    return svg(760, 404, b, "Example covering array CA(9; 2, 4, 3)")


# ---------------------------------------------------------------- 2. coverage: covering array vs random tests
def first_cover_curve(a: np.ndarray, t: int, v: int) -> np.ndarray:
    """cov[n] = number of t-way (columns, values) combinations covered by the first n rows."""
    n, k = a.shape
    first = []
    for cols in combinations(range(k), t):
        code = np.zeros(n, dtype=np.int64)
        for c in cols:
            code = code * v + a[:, c]
        f = np.full(v ** t, n + 1, dtype=np.int64)       # n+1 = never covered
        np.minimum.at(f, code, np.arange(1, n + 1))
        first.append(f)
    first = np.concatenate(first)
    hist = np.bincount(first, minlength=n + 2)[: n + 1]
    return np.cumsum(hist)


def fig_coverage() -> tuple[str, dict]:
    t, k, v = 3, 21, 3
    total = len(list(combinations(range(k), t))) * v ** t        # 1330 * 27 = 35,910
    ca = read_array(ROOT / "arrays" / "cyclic_starter_B_n20.txt")
    assert ca.shape == (63, 21) and verify(ca, t, v).ok
    ca_cov = first_cover_curve(ca, t, v) / total * 100
    rng = np.random.default_rng(SEED)
    runs, rows = 50, 900
    curves, full_at = [], []
    for _ in range(runs):
        r = rng.integers(0, v, size=(rows, k))
        c = first_cover_curve(r, t, v)
        assert c[-1] == total, "increase rows"
        curves.append(c / total * 100)
        full_at.append(int(np.argmax(c == total)))
    curves = np.array(curves)
    med, lo, hi = np.median(curves, 0), curves.min(0), curves.max(0)
    stats = {"total": total, "random_full_median": int(np.median(full_at)), "random_full_min": min(full_at),
             "random_full_max": max(full_at), "random_cov_at_63_median": float(med[63])}

    W, H, L, R, T, B = 760, 430, 70, 200, 78, 58
    xmax = 50 * int(np.ceil(max(full_at) / 50))
    X = lambda n: L + n / xmax * (W - L - R)
    Y = lambda p: T + (100 - p) / 100 * (H - T - B)
    b = [text(24, 32, "Covering all 35,910 three-way combinations of 21 settings with 3 options each", 17, weight="600"),
         text(24, 54, f"Our covering array finishes in 63 tests. Random tests need about "
                      f"{stats['random_full_median']} (median of {runs} simulated runs).", 13, INK2)]
    for p in range(0, 101, 20):
        b.append(f'<line x1="{L}" x2="{W - R}" y1="{Y(p):.1f}" y2="{Y(p):.1f}" stroke="{GRID}"/>')
        b.append(text(L - 8, Y(p) + 4, f"{p}%", 11, INK2, "end"))
    for n in range(0, xmax + 1, 100):
        b.append(text(X(n), H - B + 18, str(n), 11, INK2, "middle"))
    b.append(text((L + W - R) / 2, H - 14, "number of tests", 12, INK2, "middle"))
    b.append(text(18, (T + H - B) / 2, "combinations covered", 12, INK2, "middle",
                  extra=f'transform="rotate(-90 18 {(T + H - B) / 2})"'))
    xs = np.arange(0, xmax + 1)
    band = [f"{X(n):.1f},{Y(hi[min(n, rows)]):.1f}" for n in xs] + \
           [f"{X(n):.1f},{Y(lo[min(n, rows)]):.1f}" for n in xs[::-1]]
    b.append(f'<polygon points="{" ".join(band)}" fill="{ORANGE}" opacity="0.15"/>')
    b.append(f'<polyline points="{" ".join(f"{X(n):.1f},{Y(med[min(n, rows)]):.1f}" for n in xs)}" '
             f'fill="none" stroke="{ORANGE}" stroke-width="2"/>')
    cax = list(range(0, 64)) + [xmax]
    b.append(f'<polyline points="{" ".join(f"{X(n):.1f},{Y(ca_cov[min(n, 63)]):.1f}" for n in cax)}" '
             f'fill="none" stroke="{BLUE}" stroke-width="2.5"/>')
    b.append(f'<circle cx="{X(63):.1f}" cy="{Y(100):.1f}" r="5" fill="{BLUE}" stroke="{SURFACE}" stroke-width="2"/>')
    b.append(text(X(63) + 8, Y(100) - 10, "63 tests: 100%", 12, INK, weight="600"))
    m = stats["random_full_median"]
    b.append(f'<line x1="{X(m):.1f}" x2="{X(m):.1f}" y1="{Y(100):.1f}" y2="{H - B}" stroke="{INK2}" stroke-dasharray="3 4"/>')
    b.append(text(X(m) + 6, Y(8), f"random: 100% at ~{m}", 12, INK2))
    b.append(text(X(63) + 8, Y(med[63]) + 18, f"random at 63 tests: {med[63]:.0f}%", 12, INK2))
    lx = W - R + 16
    b.append(f'<line x1="{lx}" x2="{lx + 22}" y1="{Y(100) + 4}" y2="{Y(100) + 4}" stroke="{BLUE}" stroke-width="2.5"/>')
    b.append(text(lx + 28, Y(100) + 8, "CA(63; 3, 21, 3)", 12))
    b.append(f'<line x1="{lx}" x2="{lx + 22}" y1="{Y(100) + 28}" y2="{Y(100) + 28}" stroke="{ORANGE}" stroke-width="2"/>')
    b.append(text(lx + 28, Y(100) + 32, "random tests (median)", 12))
    b.append(f'<rect x="{lx}" y="{Y(100) + 44}" width="22" height="10" fill="{ORANGE}" opacity="0.15"/>')
    b.append(text(lx + 28, Y(100) + 53, f"range of {runs} runs", 12))
    b.append(text(lx, Y(40), "Exhaustive testing:", 12, INK2))
    b.append(text(lx, Y(40) + 17, "3²¹ = 10,460,353,203", 12, INK2))
    b.append(text(lx, Y(40) + 34, "tests", 12, INK2))
    b.append(text(24, H - 14 + 0, "", 1))
    b.append(text(W - 16, H - 14, f"Simulated (seed {SEED}); covering-array curve uses the saved row order.", 10, INK2, "end"))
    return svg(W, H, b, "Coverage of 3-way combinations: covering array versus random tests"), stats


# ---------------------------------------------------------------- 3. the record in context
def fig_record() -> str:
    t, v = 3, 3
    ks = list(range(4, 41))
    best = {k: records.best_known(t, k, v).N for k in ks}
    W, H, L, R, T, B = 760, 400, 70, 30, 78, 58
    ymax = 10 * int(np.ceil(max(best.values()) / 10))
    X = lambda k: L + (k - ks[0]) / (ks[-1] - ks[0]) * (W - L - R)
    Y = lambda n: T + (ymax - n) / ymax * (H - T - B)
    b = [text(24, 32, "Best known number of tests for strength 3 with 3 options per setting", 17, weight="600"),
         text(24, 54, "Fewest tests known to cover every 3-way combination, by number of settings "
                      "(Colbourn tables, Nov 2024 snapshot).", 13, INK2)]
    for n in range(0, ymax + 1, 20):
        b.append(f'<line x1="{L}" x2="{W - R}" y1="{Y(n):.1f}" y2="{Y(n):.1f}" stroke="{GRID}"/>')
        b.append(text(L - 8, Y(n) + 4, str(n), 11, INK2, "end"))
    for k in range(5, 41, 5):
        b.append(text(X(k), H - B + 18, str(k), 11, INK2, "middle"))
    b.append(text((L + W - R) / 2, H - 14, "number of settings (k)", 12, INK2, "middle"))
    b.append(text(18, (T + H - B) / 2, "tests (N)", 12, INK2, "middle", extra=f'transform="rotate(-90 18 {(T + H - B) / 2})"'))
    b.append(f'<line x1="{L}" x2="{W - R}" y1="{Y(27):.1f}" y2="{Y(27):.1f}" stroke="{INK2}" stroke-dasharray="4 4"/>')
    b.append(text(W - R - 4, Y(27) + 16, "lower bound: 3³ = 27 tests", 11, INK2, "end"))
    pts = []
    for k in ks:
        x1, x2 = X(max(k - 0.5, ks[0])), X(min(k + 0.5, ks[-1]))
        pts += [f"{x1:.1f},{Y(best[k]):.1f}", f"{x2:.1f},{Y(best[k]):.1f}"]
    b.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{BLUE}" stroke-width="2"/>')
    assert best[21] == 66
    b.append(f'<line x1="{X(21):.1f}" x2="{X(21):.1f}" y1="{Y(66) + 6:.1f}" y2="{Y(63) - 6:.1f}" stroke="{INK}" '
             f'stroke-width="1.5" marker-end="url(#arr)"/>')
    b.insert(0, f'<defs><marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" '
                f'orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker></defs>')
    b.append(f'<circle cx="{X(21):.1f}" cy="{Y(66):.1f}" r="5" fill="{SURFACE}" stroke="{BLUE}" stroke-width="2"/>')
    b.append(f'<circle cx="{X(21):.1f}" cy="{Y(63):.1f}" r="6" fill="{ORANGE}" stroke="{SURFACE}" stroke-width="2"/>')
    b.append(text(X(21) - 12, Y(66) - 10, "previous best: 66", 12, INK2, "end"))
    b.append(text(X(21) + 12, Y(63) + 22, "this project: 63 (k = 21)", 12, INK, weight="600"))
    b.append(f'<line x1="{L + 8}" x2="{L + 30}" y1="{T + 2}" y2="{T + 2}" stroke="{BLUE}" stroke-width="2"/>')
    b.append(text(L + 36, T + 6, "best known before (Nov 2024 snapshot)", 12))
    b.append(f'<circle cx="{L + 19}" cy="{T + 24}" r="5" fill="{ORANGE}"/>')
    b.append(text(L + 36, T + 28, "new record, accepted into Smolen's table (Oct 2026)", 12))
    return svg(W, H, b, "Best known covering array sizes for t = 3, v = 3, with the new k = 21 record")


# ---------------------------------------------------------------- 4. structure of the record array
def fig_structure() -> str:
    x = [int(c) for c in "01210221211222201110"]
    rows = []
    for s in range(3):
        for i in range(20):
            rows.append([(x[(c - i) % 20] + s) % 3 for c in range(20)] + [s])
    rows += [[s] * 21 for s in range(3)]
    a = np.array(rows)
    assert verify(a, 3, 3).ok
    saved = read_array(ROOT / "arrays" / "cyclic_starter_B_n20.txt")
    assert sorted(map(tuple, a.tolist())) == sorted(map(tuple, saved.tolist())), "differs from saved array"
    cs, gap, L, T = 10, 8, 92, 96
    def cx(n):  # column (test) n -> x, with gaps between the 4 blocks
        return L + n * cs + gap * min(n // 20, 3)
    W = int(cx(62) + cs + 30)
    H = T + 21 * cs + 4 + 92
    b = [text(24, 32, "Inside the record: CA(63; 3, 21, 3) drawn as 21 settings × 63 tests", 17, weight="600"),
         text(24, 54, "One 20-symbol starter, rotated 20 ways; three copies shifted by +0, +1, +2 (mod 3); "
                      "one extra setting; 3 constant tests.", 13, INK2)]
    for n in range(63):
        for r in range(21):
            yy = T + r * cs + (4 if r == 20 else 0)
            b.append(f'<rect x="{cx(n)}" y="{yy}" width="{cs - 1}" height="{cs - 1}" fill="{SYM[a[n, r]]}"/>')
    for blk, lab in enumerate(["starter + 0", "starter + 1", "starter + 2"]):
        b.append(text(cx(blk * 20) + 10 * cs, T - 10, lab, 12, INK2, "middle"))
    b.append(text(cx(60) + 1.5 * cs, T - 10, "const.", 12, INK2, "middle"))
    b.append(text(L - 8, T + 10 * cs, "settings 1–20", 11, INK2, "end"))
    b.append(text(L - 8, T + 20 * cs + 12, "setting ∞", 11, INK2, "end"))
    yl = T + 21 * cs + 34
    for s in range(3):
        b.append(f'<rect x="{L + s * 70}" y="{yl - 10}" width="12" height="12" fill="{SYM[s]}"/>')
        b.append(text(L + s * 70 + 18, yl, f"option {s}", 12))
    b.append(text(L, yl + 26, "Starter x = 01210221211222201110. Test (i, s) puts x[c − i] + s (mod 3) in setting c, and s in setting ∞.",
                  11, INK2))
    b.append(text(L, yl + 44, "Within a block each test is the previous one rotated by one setting (the diagonal stripes). Strength 3 "
                  "reduces to two conditions on x.", 11, INK2))
    return svg(max(W, 820), H, b, "Structure of the CA(63; 3, 21, 3) array")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "what-is-a-covering-array.svg").write_text(fig_what_is(), encoding="utf-8")
    cov, stats = fig_coverage()
    (OUT / "coverage-vs-random.svg").write_text(cov, encoding="utf-8")
    (OUT / "record-t3-v3.svg").write_text(fig_record(), encoding="utf-8")
    (OUT / "ca63-structure.svg").write_text(fig_structure(), encoding="utf-8")
    print(stats)


if __name__ == "__main__":
    main()

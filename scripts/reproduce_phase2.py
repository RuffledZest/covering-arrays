"""Phase 2: build every reproduction, save it with provenance, and write the summary.

    python scripts/reproduce_phase2.py            # all jobs
    python scripts/reproduce_phase2.py rms bush   # only jobs whose name contains one of the words

Outputs: arrays/*.txt + *.json, docs/phase-2/reproductions.csv. Deterministic: no randomness in
the algebraic jobs; the CPHF jobs read stored ingredients from data/ingredients/ (made by
scripts/search_cphf.py with a recorded seed).
"""

from __future__ import annotations

import csv
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ca.constructions.bush import bush_oa  # noqa: E402
from ca.constructions.cphf import expand, rms_cphf, uncovered_sets  # noqa: E402
from ca.constructions.cyclotomy import cyclotomy_ca  # noqa: E402
from ca.constructions.doubling import ck_double  # noqa: E402
from ca.constructions.fuse import fuse_times  # noqa: E402
from ca.constructions.rms import rms_array  # noqa: E402
from ca.provenance import save  # noqa: E402

OUT = ROOT / "docs" / "phase-2" / "reproductions.csv"
INGREDIENTS = ROOT / "data" / "ingredients"

BUSH = "Bush (1952), Ann. Math. Statist. 23, 426-434"
CKRS = "Colbourn, Keri, Rivas Soriano, Schlage-Puchta (2010), Lemma 3.1 (fuse)"
CK = "Chateauneuf, Kreher (2002), J. Combin. Des. 10, 217-238, Thm 4.5"
RMS = "Raaphorst, Moura, Stevens (2014), Des. Codes Cryptogr. 73, 949-968"
SMC = "Sherwood, Martirosyan, Colbourn (2006), J. Combin. Des. 14, 202-213"
CYC = "Colbourn (2010), Covering arrays from cyclotomy, Des. Codes Cryptogr. 55, 201-219; Groemping (2026) Sec. 6.1"


def jobs():
    # Orthogonal arrays from finite fields
    for t, qs in [(2, [3, 4, 5, 7, 8, 9]), (3, [3, 4, 5, 7, 8, 9]), (4, [4, 5, 7, 8]), (5, [5])]:
        for q in qs:
            yield (f"bush_t{t}_q{q}", lambda q=q, t=t: bush_oa(q, t), t, q,
                   "Bush orthogonal array", {"q": q, "t": t}, [BUSH])

    # Chateauneuf-Kreher doubling with Bush ingredients
    for q, k3, t2 in [(5, 6, 2), (7, 8, 2), (8, 9, 2), (9, 10, 2), (11, 12, 2)]:
        def build(q=q, k3=k3):
            d3 = bush_oa(q, 3)[:, :k3]
            d2 = bush_oa(q, 2)[:, :k3]
            return ck_double(d3, d2, q)
        yield (f"ckdouble_t3_q{q}", build, 3, q, "Chateauneuf-Kreher doubling",
               {"D3": f"Bush OA({q}^3; 3, {k3}, {q}) (first {k3} columns)",
                "D2": f"Bush OA({q}^2; 2, {k3}, {q}) (first {k3} columns)"}, [CK, BUSH])

    # Raaphorst-Moura-Stevens
    for q in [3, 4, 5, 7, 8, 9, 11]:
        yield (f"rms_q{q}", lambda q=q: rms_array(q), 3, q, "Raaphorst-Moura-Stevens",
               {"q": q, "alpha": "smallest primitive element of GF(q^3) = GF(q)[x]/(f), f from ca.gf"}, [RMS])

    # RMS fused (exact table rows: v=8 k=91 N=1455, v=10 k=133 N=2659)
    for q, times in [(9, 1), (11, 1)]:
        yield (f"rms_q{q}_fuse{times}", lambda q=q, times=times: fuse_times(rms_array(q), q, times),
               3, q - times, "Raaphorst-Moura-Stevens + fuse", {"q": q, "fuse_steps": times}, [RMS, CKRS])

    # Fusion down to v = 6 (target slices), compared with the current v = 6 records
    fuse6 = [
        ("bush_t2_q7_fuse1", lambda: fuse_times(bush_oa(7, 2), 7, 1), 2, "Bush OA(49; 2, 8, 7)"),
        ("bush_t3_q7_fuse1", lambda: fuse_times(bush_oa(7, 3), 7, 1), 3, "Bush OA(343; 3, 8, 7)"),
        ("bush_t4_q7_fuse1", lambda: fuse_times(bush_oa(7, 4), 7, 1), 4, "Bush OA(2401; 4, 8, 7)"),
        ("bush_t3_q8_fuse2", lambda: fuse_times(bush_oa(8, 3), 8, 2), 3, "Bush OA(512; 3, 10, 8)"),
        ("bush_t4_q8_fuse2", lambda: fuse_times(bush_oa(8, 4), 8, 2), 4, "Bush OA(4096; 4, 9, 8)"),
        ("ckdouble_t3_q7_fuse1",
         lambda: fuse_times(ck_double(bush_oa(7, 3), bush_oa(7, 2), 7), 7, 1), 3, "CK doubling CA(637; 3, 16, 7)"),
        ("rms_q7_fuse1", lambda: fuse_times(rms_array(7), 7, 1), 3, "RMS CA(685; 3, 57, 7)"),
        ("rms_q8_fuse2", lambda: fuse_times(rms_array(8), 8, 2), 3, "RMS CA(1023; 3, 73, 8)"),
    ]
    for name, build, t, src in fuse6:
        yield (name, build, t, 6, "fuse to v=6", {"ingredient": src}, [CKRS])

    # Cyclotomy (prime q). q = 127 type 3a would be the table's CAN(3,128,6) <= 762 but fails
    # verification (see docs/reading-notes/cyclotomy.md); type 4a with the same q gives 768.
    for q, v, ctype in [(37, 4, "4a"), (53, 4, "3a"), (103, 6, "4a"), (151, 6, "3a"), (163, 6, "3a"),
                        (127, 6, "4a")]:
        yield (f"cyclotomy_t3_v{v}_q{q}_{ctype}", lambda q=q, v=v, ctype=ctype: cyclotomy_ca(q, v, ctype),
               3, v, "Cyclotomy (Colbourn 2010)", {"q": q, "type": ctype, "primitive_root": "smallest"}, [CYC])

    # CPHF: RMS as a 2-row CPHF (independent determinant check, then expansion)
    for q in [4, 5, 7]:
        def build(q=q):
            H = rms_cphf(q)
            assert not uncovered_sets(H, q), "RMS CPHF has an uncovered triple"
            return expand(H, q)
        yield (f"cphf_rms_q{q}", build, 3, q, "CPHF expansion (RMS as a 2-row CPHF)",
               {"q": q, "cphf_rows": 2, "form": "CPHF, N = n(q^t-1)+1"}, [RMS, SMC])

    # CPHF: stored 2-row (S)CPHFs found by scripts/search_cphf.py
    for path in sorted(INGREDIENTS.glob("*.json")):
        meta = json.loads(path.read_text(encoding="utf-8"))
        def build(meta=meta):
            H = np.array(meta["cphf"], dtype=np.int64)
            assert not uncovered_sets(H, meta["q"]), "stored CPHF has an uncovered t-set"
            return expand(H, meta["q"], sherwood=meta["sherwood"])
        yield (f"cphf_{path.stem}", build, meta["t"], meta["q"],
               f"{'SCPHF' if meta['sherwood'] else 'CPHF'} expansion (searched ingredient)",
               {k: meta[k] for k in ("q", "t", "n", "k", "sherwood", "seed", "search")}, [SMC], meta["seed"])


def main(argv: list[str]) -> int:
    rows = []
    for job in jobs():
        name, build, t, v, construction, params, refs, *seed = job
        if argv and not any(w in name for w in argv):
            continue
        t0 = time.perf_counter()
        a = build()
        rec = save(a, t, v, name=name, construction=construction, params=params, references=refs,
                   seed=seed[0] if seed else None)
        dt = time.perf_counter() - t0
        snap = rec["snapshot"]
        vers = "; ".join(f"{k}={r['exit']}" for k, r in rec["verifiers"].items())
        print(f"{name:24s} CA({rec['N']}; {t}, {rec['k']}, {v})  verified={rec['verified']}  "
              f"table={snap.get('table_N')} (k'={snap.get('table_row_k')})  {snap['status']}  [{vers}] {dt:.1f}s")
        rows.append({"name": name, "t": t, "k": rec["k"], "v": v, "N": rec["N"],
                     "construction": construction, "verified": rec["verified"],
                     "table_N": snap.get("table_N"), "table_row_k": snap.get("table_row_k"),
                     "table_source": snap.get("table_source"), "status": snap["status"],
                     "dont_cares": rec["dont_cares"]})
    if not argv:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        with open(OUT, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        print(f"wrote {OUT.relative_to(ROOT)}")
    return 0 if all(r["verified"] for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

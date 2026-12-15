# Results so far (Phases 0–5b)

*Consolidated 2026-10-25; CA(63; 3, 21, 3) status updated 2026-11-01. One line per item: what it is, its status, and where the evidence is. Statuses use
the §5 words of docs/METHOD.md: **reproduced** (same N and k as a table row), **matched** (same N, table row has larger
k), **candidate improvement** (below every table we could check), **accepted record** (a candidate merged into
Smolen's table), **negative result**, or **known already**. The one outbound submission is CA(63; 3, 21, 3)
(owner-approved, Smolen's PR #3, merged 2026-10-31); nothing else has been published or submitted. All work was done with an AI assistant (Claude);
every array is checked by our verifier and by ca-tools' independent `ca_verify`.*

## Headline

| item | status | evidence |
| --- | --- | --- |
| **CA(63; 3, 21, 3)**, one-starter cyclic array (variant B: Z₂₀ + ∞, developed mod 3, 3 constant rows) | **accepted record**: merged into Smolen's table 2026-10-31 (PR #3, merge 3718f83; bot commit 3f71ca8, VERIFIED, previous best 66). Novelty check complete as far as public sources allow, with caveats. | `arrays/cyclic_starter_B_n20.{txt,json}`; `docs/results/CA63_3_21_3.md`; proof `docs/proofs/cyclic-starter.md`; 4 verifiers + the owner's rebuild; Smolen's submission check passes locally |

Caveats on the record (from the result note; acceptance does not remove them): Torres-Jimenez's t = 3 / v = 3 array files were never
archived, so they could not be checked; the "Cyclic (Colbourn)" construction is unpublished, and our array is
most likely an unrecorded member of that family, not a new method. It improves no other table entry.

## Saved arrays (69, all verified by both verifiers)

| group | count | status |
| --- | ---: | --- |
| Table rows rebuilt exactly (Bush OAs, CK doublings, RMS, CPHF-RMS, cyclotomy, cyclic starters, orbit forms, fused RMS q = 11 → 10 and 9 → 8) | 46 | reproduced |
| Strength-2 ingredients CA(15; 2, k, 3), k = 11–18 (orbit-starter SAT) | 12 | matched |
| Fusion and other documented negatives (fused Bush / CK / RMS to v = 6, RMS q = 3, cyclotomy q = 127 type 4a = 768) | 10 | above table, kept as evidence |
| CA(63; 3, 21, 3) | 1 | accepted record (Smolen's table, 2026-10-31) |

Counts use §5's definitions. Three arrays counted here as reproduced (`orbit_t2_v3_k20_N15_*`, `orbit_t3_v3_k14_N45_*`, `orbit_t3_v3_k16_N51_*`, each equal to a table row's N and k) say "matched" in their sidecars' `claim_status`; the sidecars' `snapshot.status` says reproduced.

Provenance sidecars (`arrays/*.json`) give construction, parameters, commit, date, both verifiers' output and
the table value at the time.

## By phase

| phase | main results | status | report |
| --- | --- | --- | --- |
| 0 Setup | Private repo, snapshot pinned (sha256), CI, fresh-clone install green on Windows | done | `phase-reports/phase-0.md` |
| 1 Foundation | Own verifier (Python reference, numpy, C), negative tests. **All 5 verifiers agree on 118 test arrays.** `records.py`. All 254 source labels for t = 3–4, v = 3–6 classified; ranked target list | done | `phase-1.md`, `docs/phase-1/` |
| 2 Reproduce | **35 table rows reproduced** at the time (Bush, CK doubling, RMS, fused RMS, cyclotomy; CPHF expansion). CAN(3, 128, 6) ≤ 762 not supported (768 instead): **known already**, Smolen found it first. Fusion v = 7–9 → 6 never beats a v = 6 record: **negative result**. 2-row CPHF annealing: none found (negative). ca-tools `ca_verify.py` false positive on out-of-range symbols: found, the owner posted the issue | done | `phase-2.md` |
| 3 | *A review of a third-party construction; not part of this public repository.* | done | n/a |
| 4 Extend (ingredients for CK doubling) | Exhaustive one-starter cyclic search: reproduced CA(45; 3, 14, 3), CA(51; 3, 16, 3), CA(66; 3, 22, 3); **found CA(63; 3, 21, 3)**. Plain SAT for strength-2 ingredients: all 6 UNKNOWN (negative) | done | `phase-4.md` |
| 5a Cyclic family (orbit-starter SAT) | Cyclic-invariant SAT gave 13 CA(15; 2, k, 3) matches, refuted 75 forms (65 in T3, among them all 13 finished N = 14 forms; 10 in T1); rebuilt CK records CA(75; 3, 28, 3) and CA(81; 3, 32, 3); two-starter forms rebuilt 45/51. v = 4–6 settled nothing. 75 UNSAT answers agree with a second solver (not DRAT-certified) | done | `phase-5a.md` |
| 5b Rerun, design, consolidation | Rerun R1 (see below); design note for v = 4–6; this file; a submission draft | done | `phase-5b.md` |

## Phase 5b rerun R1 (T1 / T1b forms that never ran, smallest first, 60 min)

Ran 60.0 min (budget 60), 207 forms: **0 SAT, 123 UNSAT, 78 UNKNOWN, 6 not run.** Nothing reached the gate.
All refuted forms are far below the table (N/best ≤ 0.67); every form closer to the table stayed UNKNOWN at the
120 s cap. Sanity check: all 24 forms with N = 27 (k = 12–55) were UNSAT, as the Bush bound requires. UNSATs not
cross-checked with a second solver. Status: **negative result**. Details: `phase-reports/phase-5b.md`.

## Proofs written

| proof | for | open steps |
| --- | --- | --- |
| `docs/proofs/phase-2-constructions.md` | Bush, doubling, fusion, CPHF expansion | none flagged |
| `docs/proofs/rms-column-reversal.md` | RMS column-reversal theorem (Phase 2 ingredient) | none flagged |
| `docs/proofs/cyclic-starter.md` | one-starter cyclic variants A–C (Phase 4) | none flagged |
| `docs/proofs/orbit-starter.md` | orbit-starter forms and the SAT encoding (Phase 5a) | none flagged |

Cyclotomy (Colbourn 2010) has no general proof here: which (q, type) works is checked per array.

## Negative results worth keeping

- Plain SAT for CA(15; 2, 20, 3) and similar: UNKNOWN at 10 min (Phase 4); cyclic-invariant SAT solves it in seconds (Phase 5a).
- No 14-row array in any of the 13 finished orbit forms for CA(14; 2, k, 3), k = 11–16, 22–24 (Phase 5a). Not a bound on CAN.
- Free orbit-starter SAT at v = 4–6: nothing finished in 180–300 s, even at 168k clauses; 449 forms over 6M clauses (Phase 5a). Design response: `docs/notes/algebraic-starters-v4-6.md`.
- Variant B has no solution at k = 22; variant C none at k = 21 (exhaustive, Phase 4).

## Open items (owner's decisions)

- Smolen submission: sent; merged 2026-10-31.
- Whether to run anything from the v = 4–6 design note (needs a proof step and a plan first).
- DRAT checking of the UNSAT answers (needs a software install).

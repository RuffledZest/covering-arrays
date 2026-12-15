# Phase 5b: novelty update, rerun of the untried v = 3 forms, design note, consolidation

Date: 2026-10-25 · Status: **done; review gate passed (fixes below); stopped for the owner**

Owner's instructions after approving Phase 5a. Plan with budget (written before the rerun):
`docs/phase-5b/plan.md`. Nothing outbound.

## 1. Novelty update for CA(63; 3, 21, 3)

The owner searched Torres-Jimenez's site on the Wayback Machine (6,495 archived URLs under `tamps.cinvestav.mx`,
filtered by "covering", "CA", "jtj" and ".txt"; all 98 URLs under `~jtj/` reviewed). Recorded exactly as
reported, with its caveats:
- The repository stored arrays as `~jtj/CA/v{v}/t{t}/N…k…v…t….ca`; the only array file ever archived is
  `~jtj/CA/v2/t2/N4k3v2^3t2.ca`. No t = 3 or v = 3 file was archived.
- The index page `~jtj/CA.php` has one archive record (2022-04-19 23:05:11); neither the normal nor the raw
  (`id_`) retrieval returns content.
- His group's ternary strength-3 results (AG-TJ-H) are in the snapshot at k = 20 (59) and k = 24 (71), with
  nothing at k = 21 (re-checked against `colbourn_catalogue.csv`).

New status: **candidate improvement; novelty check complete as far as public sources allow.** Updated in
`docs/results/CA63_3_21_3.md`, the sidecar `arrays/cyclic_starter_B_n20.json` (`claim_status`, plus a
`claim_status_updated` field; array and hash unchanged) and `scripts/save_phase4_arrays.py` (same `claim_status` string; a regeneration would drop the
`claim_status_updated` field, which exists only in the sidecar). We also re-checked Smolen's table at its newest commit, `c63621d`
(2026-10-25 15:36 UTC): still 66 at k = 21, nothing lower for k ≥ 21 (commit, table sha256 and rows in
`docs/phase-5b/smolen_c63621d.json`; also added to the result note's novelty table).

## 2. Rerun R1

**Ran 21:59:44–22:59:41 (60.0 min wall clock ≤ 60), 3 workers, 120 s cap; solver time 179 min summed over the
workers (59.7 min per worker).** No instance ran past its cap; no error. Log: `docs/phase-5b/runs.csv` (207 rows).
No gate was reached (`build/gate/` was never created).

| source | forms | SAT | UNSAT | UNKNOWN | not run |
| --- | ---: | ---: | ---: | ---: | ---: |
| T1 (two starters) | 49 | 0 | 24 | 25 | 0 |
| T1b (one starter, o ≥ 2 orbits) | 158 | 0 | 99 | 53 | 6 |
| **total** | **207** | **0** | **123** | **78** | **6** |

- **No SAT, so nothing below the table and no new match.** No novelty check was needed.
- **The UNSATs are all far from the table.** Every refuted form has N ≤ 48 and N/best ≤ 0.67 (the closest:
  N = 30 at k = 10–11, best 45). These are the forms Phase 5a's order put last because they were furthest
  below the table. Each says only "no array of this form exists"; none is a bound on CAN, and none changes
  any table entry. Refuted encodings go up to 2.39M clauses; the slowest took 116 s.
- **Sanity check passed:** all 24 forms with N = 27 (k = 12–55) came back UNSAT, as the Bush bound requires
  (index-1 OA, t = 3, v = 3 has k ≤ 4). (The plan's wording of this check was too strong; see its amendment.)
- **The forms closest to the table stay open.** All 78 UNKNOWN (193k–2.49M clauses; 75 at the 120 s cap,
  3 at the deadline) (N/best 0.38–0.73) include every form with N/best above 0.67, e.g. N = 72 at k = 49 (best 99), N = 45 at
  k = 21 (best 63, ours), N = 54 at k = 28 (best 75). The 6 not run are the largest (≥ 2.49M clauses).
- Of the 39 forms under 200k clauses, 38 were UNSAT and 1 UNKNOWN: Phase 5a's guess that small v = 3 forms
  would settle quickly was right, but they were not the interesting ones.
- **UNSAT answers are solver answers (CaDiCaL), not certificates**, and unlike Phase 5a's they were **not**
  re-solved with a second solver: that would be compute outside the 60 min budget, and these refutations carry
  little weight. Can be done with `scripts/crosscheck_unsat.py` if wanted.

**Conclusion.** Within these budgets the multi-orbit and two-starter v = 3 forms do not reach the table. The
forms closest to the table (N/best 0.68–0.73) need more than 120 s each at 0.2–2.5M clauses. Together with Phase 5a, this
closes the free orbit-starter line at v = 3 for us unless the owner wants larger per-instance caps.

## 3. Design note for v = 4–6

`docs/notes/algebraic-starters-v4-6.md`. Design only, nothing run. Three forms:
- **A, multiplier-invariant starters** (any v): the starter is affine-invariant under a multiplier group
  M ≤ Z_n^×. Unknowns drop from n digits to the number of M-orbits (e.g. 21 → 5, 35 → 5), and t-set orbits
  drop by up to |M|. Cyclotomy is a special case. Needs one new lemma (invariance under Z_n ⋊ M), flagged
  unproved.
- **B, field-element / LFSR starters** (v = 4, 5): trace sequences over GF(q^m). Flags that for v = 4 the
  natural symbol group is GF(4)⁺ ≅ Z₂², which Phase 5a did not use, and that the RMS and Shokri–Moura papers
  must be read first so a known family is not re-derived as ours.
- **C, v = 6 via Z₂ × Z₃**: notes that Z₆ ≅ Z₂ × Z₃ is not a new symbol group; only algebraic product starters
  shrink the search, and coverage does not factor, so this is an untested hypothesis.

Observation recorded in the note: the Phase 1 target list has only 2 (v = 4) and 3 (v = 5) strength-3 targets
but 77 at v = 6, where Form B does not apply.

## 4. Consolidation and drafts

- `docs/RESULTS.md`: every result so far with its status and evidence (69 saved arrays: 46 reproduced, 12
  matched, 10 documented negatives,  1 candidate).
- Draft (**not sent**; not part of this public repo):
  - Smolen submission: `submissions/<slug>/claims.csv` plus the array, in the format of his
    `submissions/README.md` (ca-tools `c63621d`). His own `tools/check_submission.py`, run locally in WSL on a
    scratch clone without `--apply`: **PASS, verified, exceeds_table, previous best 66**, canonical sha256 equal
    to ours, 3 constant rows. Report saved next to the draft. Credit, slug and source_detail need the owner's
    choice (listed in the drafts README).

## Rules check (docs/METHOD.md §5)

- Verification: no new arrays were saved this phase (R1 found none). The draft submission's array is the
  existing `arrays/cyclic_starter_B_n20.txt`, byte-identical (sha256 `72bc81f2…fecd62`); Smolen's own check
  re-verified it.
- Provenance: the CA(63) sidecar keeps its original generation commit and verifier results; only
  `claim_status` changed, and the change is recorded in `claim_status_updated`.
- Novelty: still "candidate improvement", not "improved": the check is complete only as far as public sources
  allow, with the caveats in §1. Nothing else is claimed.
- Proofs: the design note's new lemmas are flagged unproved; nothing was run on them.
- No publishing or outreach: the draft is unsent. Fetching Smolen's public README, table and tools and
  running his checker locally (no `--apply`, nothing pushed) is read-only.
- Reproducibility: `python scripts/run_orbit_targets.py R1` (which UNKNOWNs finish depends on machine speed).

## Review gate (docs/METHOD.md §12)

A fresh reviewer sub-agent got docs/METHOD.md, this report and the repo (commit 111f92a), but no working notes. It:
- re-derived every number in this report and in `docs/RESULTS.md` (R1 counts, times, clause ranges, N/best
  ranges, the 24 N = 27 forms, sidecar categories, design-note arithmetic and target counts); all matched;
- ran the tests (366 passed);
- re-verified 8 arrays (including CA(63) and the draft copy) with our verifier, ca-tools `ca_verify.py` and
  `ca_verify.c`: all exit 0, sha256 equal to the sidecars; negative tests on CA(63) (drop a row, change a cell,
  claim t = 4) fail in both verifiers; the regeneration recipe in the submission rebuilds the array exactly;
- re-solved 5 R1 instances with CaDiCaL and Glucose 4 (19,738–1.9M clauses): all UNSAT, as logged; confirmed
  `instances("R1")` is exactly the Phase 5a T1 / T1b "not run" set;
- checked the draft against Smolen's README and against the result note.

**No blockers.** Findings and fixes:

| # | finding | fix |
| --- | --- | --- |
| 1 | Submission `construction` stated "same family as Cyclic (Colbourn)" as fact; the result note calls it an inference | Now "probably the same family … (inferred from sizes)"; Smolen's check re-run on the edited draft: still PASS, report replaced |
| 2 | The c63621d re-check of Smolen's table was not reproducible from the repo; result note's novelty table still showed only 55fd905 | `docs/phase-5b/smolen_c63621d.json` (commit, URL, table sha256, rows); row added to the result note |
| 3 | "Regeneration gives the same status" ignored the new `claim_status_updated` field, which only the sidecar has | Wording corrected in §1 |
| 4 | Runner logs every UNKNOWN as "killed at deadline", though 75 of 78 (and 165 in Phase 5a) were cap kills | Runner now writes "killed at cap" or "killed at target deadline"; existing logs left as they are (the report's counts use `seconds`) |
| 5 | "`build/gate/` is empty": the directory was never created | Reworded |
| 6 | Hard-coded "own candidate CA(63; 3, 21, 3)" label in the runner | Label built from the form's own N, t, k, v |
| 7 | Design note: cyclotomy special case muddled (λ_u = 0 on the index-v subgroup) | Restated: M = GF(p)^×, λ_u = log u mod v |
| 8 | Design note: M-orbit counts hold only for a suitable subgroup of that order | Said so |
| 9 | Three arrays counted "reproduced" in RESULTS.md have "matched" in their sidecars' `claim_status` | Noted in RESULTS.md (their `snapshot.status` says reproduced); sidecars not rewritten |
| 10 | RESULTS.md: Phase 5a "refuted 65" was T3 only | Now 75 (65 T3 + 10 T1) |
| 11 | Submission `source_detail` is a recipe, not a URL or command | **Not changed:** already owner decision 2 in the drafts README (repo private) |
| 12 | Report placeholders | Filled |
| 13 | New R1 test is partly circular (same CSV filter as the selector), labels compared without target | **Not changed:** it still rebuilds the forms from `TARGETS` and checks count and order; the reviewer confirmed no T1 / T1b label collisions |

## Human gates

**Stopping for the owner,** as instructed.
- **Outbound:** the submission draft (not part of this public repo) is ready but unsent. Sending, and the credit / slug /
  source_detail choices, are the owner's.
- **Claimed improvement:** CA(63; 3, 21, 3) stays a candidate; any public claim is the owner's call.
- **Plan change:** whether to run anything from the v = 4–6 design note (it needs a proof step first), or raise
  the per-instance cap for the open v = 3 forms.
- No budget was exceeded; nothing was installed.

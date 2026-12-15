# Phase 5b plan: rerun, design note, consolidation

*Written 2026-10-25, before the rerun started. Owner's instructions after approving Phase 5a. Nothing outbound.*

1. **Rerun the v = 3 forms that never got a turn** in Phase 5a, smallest encoding first.
2. Design note on algebraic starter forms for v = 4–6 (`docs/notes/algebraic-starters-v4-6.md`). Design only;
   nothing is run.
3. `docs/RESULTS.md`, plus a draft (not sent) submission of CA(63; 3, 21, 3) for Smolen's collection.
4. Review gate (docs/METHOD.md §12), STATUS, commit, stop for the owner.

## Rerun R1

- **Instances:** the 207 forms that Phase 5a logged "not run" in T1 (49, two starters) and T1b (158, one starter on
  o ≥ 2 orbits), t = 3, v = 3 (`ca/search/orbit_targets.py`, `RERUNS`). Same forms, same current best, same
  encoding, same solver (CaDiCaL 1.5.3 via python-sat), same normalisation.
- **Order:** by encoding size (clauses), smallest first. Sizes range from 19,738 to 2.80M clauses; 39 are under
  200k and 130 under 1M. None is over the 6M per-instance limit.
- **Budget: 60 min total wall clock, hard stop; 120 s per instance; 3 workers** (`BUDGETS["R1"]`). Forms not
  started by the deadline are logged "not run". UNKNOWN means nothing.
- **Gate:** any SAT answer below the published table (snapshot or Smolen 62f5015), including N = 63 at k = 21,
  stops everything: arrays to `build/gate/`, both verifiers, full §5 novelty check, stop for the owner.
  Matches (N = current best) are saved as "matched".
- **Sanity check built in:** many small forms have N below known exact values (e.g. N = 30 at k = 10, while
  CAN(3, 5, 3) = 33 and CAN is non-decreasing in k). They must come back UNSAT; a SAT there would mean a bug.
- Log: `docs/phase-5b/runs.csv` (same columns as Phase 5a).
- Command: `python scripts/run_orbit_targets.py R1`.

## Amendment (after the run, 2026-10-25; the text above is unchanged)

- The sanity-check bullet overstated what is known: the snapshot gives CAN(3, 5, 3) ≤ 33, and I did not check
  that 33 is proved exact. The check that is safe is N = 27 at k ≥ 5: an OA of index 1, strength 3 and 3
  symbols has at most 4 columns (Bush bound, t ≥ v), so those forms must be UNSAT. All 24 such forms (k = 12–55) were.

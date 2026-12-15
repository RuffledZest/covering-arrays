# ca-tools (vendored, unmodified)

- Upstream: https://github.com/chrispbsmolen/ca-tools
- Commit: `563a2b42f6038349b3cf350d7e81dd08e5ab33d0` (HEAD on 2026-10-24)
- Fetched: 2026-10-24 from `https://raw.githubusercontent.com/chrispbsmolen/ca-tools/<commit>/<file>`
- Files: `ca_verify.py`, `ca_verify.c`, `README.md`, `LICENSE` (MIT, Christopher Smolen)

Used only as the **second, independent verifier** required by docs/METHOD.md. Nothing under `ca/` imports
it. It is run as a separate process: `python -I ca_verify.py FILE t v`, or the C build from
`scripts/build_c.py` (`build/ca_verify-catools*`).

See `docs/upstream-notes/ca-tools.md` for reproducible discrepancies, including a case where
`ca_verify.py` reports VERIFIED for a non-covering array with out-of-range symbols. Our provenance
pipeline therefore prefers the C build.

Known semantic differences from our verifier (`ca/verify`):
- ca-tools shifts 1-based symbols to 0-based (Python: whenever the smallest symbol is 1; C: when
  the symbols span exactly 1..v). Ours never shifts and reports a symbol ≥ v as an error.
  The shared test set uses 0-based symbols only, so the difference does not affect agreement.
- ca-tools C reads symbols into `int8_t` without checking v ≤ 127; ours rejects v > 127.

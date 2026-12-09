# ARGUS Test Log — evidence of record

## Cycle 1 (2026-12-08): messages adapter + store + engine

### RED evidence
Run 1 (tests authored before implementation):
```
tests/test_ingest_hermes_messages.py:13: in <module>
    from argus.model import Event
E   ModuleNotFoundError: No module named 'argus'
1 error in 0.09s
```
Run 2 (after first implementation, fixture defect):
```
sqlite3.ProgrammingError: Incorrect number of bindings supplied.
The current statement uses 9, and there are 10 supplied.
```
(fixture rows had 10 values vs 9 columns — test-side defect, fixed in tests/)

### GREEN evidence
```
.......                                                                  [100%]
7 passed in 0.03s
```
Command: `env PYTHONPATH="" PYTHONDONTWRITEBYTECODE=1 /usr/local/bin/python3 -m pytest tests -q -p no:cacheprovider`

### Defect found by real-data smoke (fixed, then suite re-run green)
`sqlite3.OperationalError: unable to open database file` — Store did not create
its data directory. Fix: makedirs parent in Store.__init__. Suite re-run: 7 passed.

### Real-data smoke (scripts/smoke_real_ingest.py, live ~/.hermes/state.db, read-only)
- limit 20,000 messages: inserted=20000 in 3.62 s → 5,529 ev/s, peak RSS 33 MB
- idempotent re-run: inserted=0, duplicate=20000 (0.35 s)
- quality flags on sample: timestamp_parsed=True 20000/20000;
  tool_calls_parsed=True 8204/20000; zero parse errors in this sample
- busiest session timeline: 1,496 events, correctly ordered, unknowns-last rule held
- NOTE: 5,529 ev/s is a WARM limited sample, not the contract A2 number; the
  full 476k run must be measured before A2 is judged.

### Not yet tested (open)
- sessions/ledger/cron/verification/spawn sources; restart-after-kill recovery;
  100k synthetic scale; adversarial content quarantine; detector FP/FN harnesses.

## Ad-hoc verification (2026-12-08, after refactor; NOT a suite-green claim)
- Script: tempfile path under $TMPDIR, prefix hermes-verify- (created, run,
  removed). Covered: Store nested-dir creation; idempotent re-ingest;
  watermark partial-resume (limit=2 -> watermark "2", full run -> 2 dup/2 ins);
  quality flags (tool_calls parse error, bad timestamp, token parse error,
  inferred token role); timeline ordering unknowns-last; empty-list tool_calls;
  streaming limit/after_id; _max_native edge cases. rc=0.
- It caught a real defect in the refactored watermark helper: mixed
  numeric/non-numeric comparison returned the wrong side ("10" vs "abc" ->
  "10" expected lexicographic "abc"). Fixed to documented semantics: numeric
  max when both numeric, else lexicographic max. Suite re-run: 7 passed.
- Re-verification after pyproject.toml (canonical `python3 -m pytest`,
  testpaths=tests): hermes-verify tempfile script rc=0 — suite 7/7, hermetic
  checks OK, smoke script end-to-end on live state.db rc=0 (2,000 rows all
  duplicate against the prior 20k ingest → script-level idempotency).
  Ad-hoc verification, not a suite-green-only claim.

- 2026-12-08 20:4x: test_report.py added at commit time (retrofit regression for the
  UI slice; [Coding] note exempts creative-UI tests until commit). RED not observed:
  module predated its test. Direct runs: pytest 8/8 rc=0; argus/report.py rc=0
  (20000 events / 578 sessions / 12 timelines regenerated from live store).

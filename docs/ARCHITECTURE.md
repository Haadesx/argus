# ARGUS Architecture v1 — 2026-12-08 (Qwen4 35B, independent judgment)

## Design decisions and why

### D1. Storage: single SQLite file (argus/data/argus.sqlite), normalized star schema
- Rationale: the ecosystem's own durable stores are SQLite (state.db, kanban.db,
  verification_evidence.db); sqlite-vec is already installed for the KB layer;
  single-file = portable, backupable, zero-service. 476K messages + 100K synthetic
  is well inside SQLite's comfortable range with proper indexing.
- Rejected: DuckDB/ClickHouse (service or extra dependency, no measured need yet);
  Postgres (service overhead on a control-plane Mac). Revisit only if A2 targets
  fail with measured evidence.
- Schema: events(event_id PK, source, native_id, session_id, kind, ts, ts_raw,
  role, model, provider, text, tool_name, token_in, token_out, finish_reason,
  parent_event_id, session_parent_id, quality_json, payload_json, schema_version);
  ingestion_runs(run_id, source, watermark, counts, status); anomalies; benchmarks.
- event_id = sha256(source + ":" + native_id)[:32] → idempotent upsert (A1).

### D2. Pluggable source adapters, one canonical Event model
- Rationale: mission §3 requires accommodating new execution environments without
  rewrite. Each source = adapter emitting canonical Events with explicit quality
  flags; store and analytics never know source schemas.
- Adapters v1: hermes_state.messages. Next: hermes_state.sessions (attribution),
  ledger, cron, verification_db, request_dumps, spawn_trees, hindsight(API).

### D3. Streaming ingestion with watermarks, never load-all
- state.db is 3.5 GB with WAL. Adapters iterate rowid cursors; engine upserts per
  row; watermark = max native id per source persisted in ingestion_runs so a
  killed run resumes (A2 restart recovery).

### D4. Uncertainty as first-class data
- Every Event carries quality_json flags (timestamp_parsed, tool_calls_parsed,
  attribution_missing, …). Analytics aggregate over flags; unknowns are reported
  as unknowns. Rationale: mission §3 "uncertainty and missing information remain
  explicitly represented".

### D5. Failure detection = pure functions over the timeline + labeled-case harness
- Detectors take an Event timeline (and sibling sources where needed), return
  Anomaly(evidence event ids, confidence). Each detector ships with a labeled
  case set (seeded synthetic + hand-labeled real); FP/FN measured per detector
  before any detector is presented as proven (A4).
- Rationale: keeps heuristics honest and testable; mirrors TDD discipline.

### D6. Interface (phase 3): local FastAPI + single-page HTML over the SQLite store
- Rationale: matches existing dashboards' stack (dashboard/, trading dashboard),
  no new service philosophy; desktop_preview can open it; queries stay < 1 s.
- Decision deferred until A8 data shape is known; contract fixes requirements,
  not the framework.

### D7. Evaluation framework (phase 2): scenario runner with acceptance criteria
- Scenarios = directory of task spec + environment fixture + grader script with
  objective checks; holdout scenarios reserved in a separate directory the
  implementation does not tune against. Runs invoke a model through a harness
  (hermes headless or a rig route), not static Q&A.

## What is reused vs rebuilt
- Reuse: Hermes's own stores as evidence sources; sqlite-vec precedent; consult
  chain scripts for reviews; hermes headless CLI for eval runs.
- Rebuild (nothing existing covers): cross-source execution reconstruction,
  failure taxonomy + FP/FN harness, harness-level evaluation, recommendations.
- Survey of existing platforms (LangSmith/Langfuse/AgentOps/OTel-GenAI/etc.) is
  running in research/platform_survey.md; findings will either adjust D-decisions
  (logged in change log) or confirm them.

## Boundaries
- Workspace-only writes; ~/.hermes read-only; no production config edits;
  secrets redacted in any emitted artifact.

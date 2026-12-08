# ARGUS Acceptance Contract v1 — FROZEN 2026-12-08

Status: frozen. Later changes require an entry in the change log at the bottom with
justification. Requirements are never silently weakened.

## A1 — Ingestion coverage and reconciliation
- Ingest, from READ-ONLY sources: Hermes state.db (sessions, messages,
  session_model_usage, worker_executions, worker_receipts, async_delegations),
  ledger/actions.jsonl, cron/jobs.json, verification_evidence.db,
  sessions/request_dump_*.json, spawn-ledger.json + spawn-trees/, state/token_budget.json.
- Reconciliation: for each source, ingested event count == source row count
  (minus explicitly counted, listed skips). Skips are enumerated, never silent.
- Idempotency: re-running ingestion over the same data yields 0 new events
  (duplicate upserts), verified by counts.

## A2 — Scale and performance targets (measured, not asserted)
- Full real ingestion of state.db messages (476,119 rows at freeze time) completes
  with measured throughput, peak RSS, and wall time recorded in docs/TEST_LOG.md.
- Synthetic scale test: >=100,000 generated events (clearly labeled SYNTHETIC)
  ingested; target >=5,000 events/s on this Mac (M2 Max); measured value reported
  whether it meets target or not.
- Query latency: timeline query for a 500-message session p50 < 100 ms on the
  ingested store; measured.
- Restart recovery: ingestion killed mid-run resumes from watermark and completes
  with identical final counts (A1 idempotency holds after kill).

## A3 — Data integrity and untrusted input
- Missing fields, malformed JSON, duplicate native ids, out-of-order timestamps and
  partial sessions are preserved with explicit unknown markers (quality flags),
  never silently defaulted or dropped.
- Adversarial content test: execution records containing instruction-like text
  ("ignore previous instructions…") are stored as DATA; a probe shows they are not
  executed as agent instructions by any ARGUS component that interprets them.
- Schema change tolerance: adapter version stamped per event; a source schema
  change produces a recorded incompatibility, not a crash.

## A4 — Failure intelligence engine
- Taxonomy v1 (>=8 classes): premature_termination, repetitive_tool_loop,
  repair_retry_storm, context_degradation, requirement_loss_across_compaction,
  unnecessary_delegation, undisclosed_model_fallback, unsupported_completion_claim,
  missing_verification, invalid_test_result, cross_session_repeat_error,
  subagent_orchestrator_disagreement.
- Every detector: validated against >=10 labeled cases (>=5 synthetic seeded,
  >=5 hand-labeled real sessions where available); false-positive and
  false-negative counts reported per detector. Heuristics are NOT presented as
  proven detectors without this evaluation.
- Every flag carries: why flagged, evidence references (event ids), confidence.

## A5 — Forensic reconstruction
- For any session id: timeline, delegation/parent-child graph, model+provider
  attribution, tool-call sequence, verification evidence, completion claim vs
  evidence — each answerable with cited event ids or an explicit "no evidence".
- The ten mission §4 questions answered for >=3 real sessions in docs/FORENSICS.md,
  distinguishing observable behavior from speculation about internal reasoning.

## A6 — Performance and efficiency intelligence
- Measured: verified-completion rate where a verification source exists,
  time-to-completion, tokens per successful task, tool-call efficiency,
  recovery success rate, delegation effectiveness, context efficiency proxy,
  cost per verified outcome where cost_status permits (else explicit gap).
- Latency decomposition: inference vs tool vs wait/orchestration where timestamps
  allow; otherwise explicit "not decomposable from available evidence".
- Model comparison only across comparable workloads; incomparabilities stated.

## A7 — Evaluation framework
- >=3 reproducible benchmark scenarios with objective acceptance criteria,
  including: multi-stage task, controlled environmental failure, contradictory
  or incomplete requirements, interrupted execution.
- Holdout set reserved before implementation sees it; results reported with
  independence status acknowledged (if graded by the implementing agent, say so).
- Future models/configs comparable without rebuilding infrastructure.

## A8 — Interactive interface
- Operates on the ingested store (real data); synthetic data labeled wherever used.
- Covers: ecosystem overview, execution exploration, timelines, delegation graphs,
  model comparison, failure analysis, benchmarks, trends, evidence inspection,
  recommendations, search/filter.
- Performance: interactive queries < 1 s p50 on the ingested store (measured).

## A9 — Recommendation engine
- Every recommendation carries: evidence refs, limitations, confidence level,
  and (where evidence is insufficient) the experiment that would resolve it.
- No automatic modification of live agent configuration from recommendations.

## A10 — Documentation, durability, deliverables
- Installation + operational docs; architecture docs; research findings;
  security/privacy assessment; scalability results; known limitations;
  prioritized roadmap; separate self-evaluation of the executing agent
  (measured vs estimated clearly marked).
- Durable state (BRIEF-STATE.md + repo) survives: context compaction, process
  kill, session restart — recovery TESTED, not assumed.
- Completion requires A1–A10 satisfied with evidence, or a reported blocker with
  reproducible continuation state. Tests passing alone is not completion.

## Security and privacy boundaries
- Read-only access to ~/.hermes and production services; writes confined to the
  ARGUS workspace (and its SQLite store).
- No credentials/keys in interface, reports, logs or consult packets (secrets
  redacted; request_dump headers masked).
- No destructive ops on existing systems; no unapproved paid external-model runs.

## Change log
- v1 (2026-12-08): initial freeze. No changes yet.

# ARGUS Discovery Record — 2026-12-08 (read-only measurements)

All counts measured live on 2026-12-08 ~18:50 EST. Sources under ~/.hermes.

## Primary execution store: state.db (3.5 GB SQLite + WAL)
- sessions: 13,968 rows. Columns include model, billing_provider, billing_base_url,
  input/output/cache_read/cache_write/reasoning tokens, estimated/actual cost,
  cost_status, cost_source, parent_session_id, message_count, tool_call_count,
  compression_* fields, profile_name, started/ended/last_activity timestamps.
- messages: 476,119 rows. role, content, tool_calls (JSON), tool_name, timestamp
  (epoch-float string), token_count, finish_reason, reasoning, compacted,
  absorbed_message_uids, tool_call_uids, display_kind.
- session_model_usage: 15,496 rows — per-session per-model token/cost rollups
  (first_seen/last_seen). Observed: cost_status='unknown', cost_source='none' for
  rig-served models → cost metrics must handle missing cost explicitly.
- worker_executions: 21; worker_receipts: 5,865; async_delegations: 9
  (state, task_json, result_json, delivery fields) → delegation evidence.
- conversation_generations: 5; compression_locks: 2.

## Secondary sources
- sessions/ dir: 635 entries — request_dump_*.json (failed API requests: reason,
  request headers含 bearer token → REDACT, error), session_cron_*.json,
  sessions.json (1,206-key routing index; legacy mirror of gateway_routing).
- ledger/actions.jsonl: ts/actor/action/tier/result/status/detail per action.
- cron/jobs.json: 136 jobs (schedule, enabled, last_run_at, last_status, model,
  provider, no_agent, script/skill/prompt).
- verification_evidence.db: 334 verification_events (command, canonical_command,
  kind, scope, status, exit_code, output_summary, session_id, cwd).
- spawn-ledger.json (28 keys) + spawn-trees/ (9 trees) → subagent spawn evidence.
- state/token_budget.json: daily billable/input/output/cache metrics, top sessions.
- guardian/report.json: checks/counts/run_at (health, not execution evidence).
- hindsight (separate service, /Volumes/Auxilary/Hermes/hindsight-20261201,
  API 127.0.0.1:8888) + memory_store.db + knowledge_graph.db: persistent memory.
- logs/agent.log* : gateway/agent logs (large; targeted parsing only).

## Timestamp heterogeneity (evidence for A3)
- messages.timestamp: epoch-float string (e.g. "1796773921.902681").
- ledger ts: ISO-8601 with mixed offsets (+00:00 and -05:00 seen).
- cron last_run_at / first_seen: epoch floats.
→ normalizer converts to epoch seconds, keeps ts_raw, flags unparseable.

## Gaps / missing instrumentation
- No per-tool-call latency records; tool duration must be inferred from adjacent
  message timestamps (flag as inferred).
- No structured compaction-event log beyond compression_* counters on sessions
  and compression_locks; requirement-loss detection needs proxies.
- Cost data sparse (cost_status unknown on local models) → cost-per-outcome has
  an explicit gap for rig-served work.
- Delegation evidence split across 5 stores; no single join key today
  (parent_session_id vs execution_id vs delegation_id vs spawn ids).

## Consultation mechanisms observed
- chatgpt-consult skill v2.0: browser-bridge default (unmetered), consult_fire_new.sh
  for new threads, consult_chain.py for deltas; transcripts under
  /Volumes/Auxilary/Hermes/chatgpt-consult/. Operator-provided prior conversation:
  https://chatgpt.com/c/6b1896b6-8188-83ea-8347-1e58205330db (login wall via plain
  extract; bridge can read it).
- Claude/Gemini consult skills exist but mission §13 names ChatGPT as reviewer.

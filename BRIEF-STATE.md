# ARGUS BRIEF-STATE — durable project state (update LAST every cycle)

Mission: build ARGUS — intelligence, observability, forensic-analysis and evaluation
platform for the autonomous agent ecosystem, starting with Hermes. Primary executing
model: Qwen4 35B (qwen4-35b-uncensored-basalt on ai-rig Basalt, 262K ctx).
Full mission text: docs/MISSION.md (verbatim copy of the operator's pasted brief).

Workspace: /Volumes/Auxilary/Hermes/argus-20261208/  (git repo, isolated;
system access read-only; no production config changes)

## Phase status
- P0 discovery:            DONE (2026-12-08) — docs/DISCOVERY.md, measured counts
- P0 acceptance contract:  DONE v1 — docs/ACCEPTANCE_CONTRACT_v1.md (frozen);
                           AMENDMENT v1.1 added post-M1 (A11/A12 + clarifications)
- P0 architecture:         DONE v1 — docs/ARCHITECTURE.md (reviewer-approved M1)
- P1 ingestion+store:      IN PROGRESS — first TDD cycle landed (tests + normalizer + SQLite store); real-data smoke pending
- P1 remaining sources:    OPEN — sessions adapter (model attribution), ledger, cron, verification_db, request_dumps, spawn_trees, hindsight
- P2 failure intelligence: OPEN — taxonomy v1 drafted in contract; detectors + labeled-case validation OPEN
- P2 performance analytics: OPEN
- P2 evaluation framework: OPEN — >=3 scenarios + holdout
- P3 interface:            FIRST SLICE LIVE 2026-12-08 20:46 — argus/report.py
                           emits site/index.html over the real store (20k events,
                           578 sessions, 12 timelines; labeled REAL DATA, no
                           synthetic); opened in desktop preview. Full §9 coverage OPEN
- P3 recommendations:      OPEN — evidence + confidence + limitations per recommendation
- Adversarial/scale:       OPEN — 100k+ synthetic events + full state.db ingestion; restart recovery; fault injection
- Consultations:           M1 CAPTURED 2026-12-08 18:58 EST (ACK verified);
                           ruling = APPROVED WITH REQUIRED CONTRACT HARDENING;
                           findings in docs/CONSULTATIONS.md; amendment v1.1
                           adopted. M2 packet due at next meaningful milestone.
- Final report:            OPEN

## Done this cycle (2026-12-08)
0. PUBLISHED 2026-12-09 01:49 UTC: GitHub repo Haadesx/argus (PUBLIC), pushed
   (commit 0efc9df lineage); GitHub Pages live at https://haadesx.github.io/argus/
   (HTTP 200, REAL-DATA label verified on the live page). Push-protection caught a
   Hugging Face token inside a conversation excerpt in docs/index.html → fixed with
   generation-time redaction in argus/report.py (TDD: RED assertion failed, then
   8/8 GREEN); pushed artifact verified 0 raw tokens; pages artifact verified.
1. Environment discovery (read-only): state.db schema+counts, sessions/ dir, ledger,
   cron store, verification_evidence.db, spawn ledger/trees, token_budget, guardian.
2. Workspace + git repo created; mission copied verbatim; contract v1 frozen.
3. TDD cycle 1 (RED→GREEN evidence in docs/TEST_LOG.md): canonical Event model,
   HermesState messages adapter, SQLite store with idempotent upserts, timeline query.
4. Literature/platform survey: DONE in-session 2026-12-08 →
   research/platform_survey.md (delegated deepseek-v4.1-flash child failed
   HTTP 401 on the opencode-zen delegation route; redone by Qwen4 35B;
   delegation-route fix is a config decision awaiting operator).

## Known defects / open questions
- messages.timestamp is epoch-float string; some rows may carry non-numeric or mixed
  tz — normalizer must keep unknown explicit (tested).
- state.db is 3.5 GB with WAL; ingestion must stream (rowid cursor), never load-all.
  MEASURED lifecycle: ids AUTOINCREMENT (stable, non-reused; 476,229 rows vs max
  485,086; 573 gaps) but source NOT append-only (147 UPDATE / 34 DELETE sites) →
  reconciliation pass + chunked read transactions required (amendment v1.1 D3).
- Cost columns mostly cost_status=unknown on local rig models — cost metrics need
  explicit "insufficient cost data" representation, not zeros presented as facts.
- Delegation tree sources are split across 5 stores (parent_session_id,
  worker_executions/receipts, async_delegations, spawn-ledger, spawn-trees) —
  reconciliation design open.

## Continuation instructions (for any future session)
1. Read this file, then docs/ACCEPTANCE_CONTRACT_v1.md and docs/TEST_LOG.md.
2. Run the suite: cd /Volumes/Auxilary/Hermes/argus-20261208 &&
   env PYTHONPATH="" PYTHONDONTWRITEBYTECODE=1 /usr/local/bin/python3 -m pytest tests -q -p no:cacheprovider
3. Next work item: sessions adapter (model/provider attribution per session) +
   ledger/cron/verification sources; then failure detectors against labeled cases.
4. Update this file LAST, before ending the turn.

# ARGUS Acceptance Contract — Amendment v1.1 (post-M1 consultation, 2026-12-08)

Status: versioned amendment. The frozen v1 (ACCEPTANCE_CONTRACT_v1.md) is preserved
unmodified; nothing in A1–A10 is weakened. This amendment ADDS requirements and
CLARIFIES evidence semantics, per the milestone-1 reviewer ruling
(docs/CONSULTATIONS.md). Change log at bottom.

## A11 — Evidentiary provenance and analytical validity (NEW)
Every material analytical conclusion must be traceable to its supporting evidence,
transformation methodology, applicable population, and known limitations:
1. Canonical events retain sufficient source identity and provenance to
   reconstruct their origin.
2. Relationships distinguish confirmed evidence from inference and unresolved
   ambiguity.
3. Aggregations avoid double-counting across overlapping evidence sources.
4. Missing information remains distinct from zero, false, failure, or success.
5. Material analytical metrics have versioned definitions and reproducible
   denominators.
6. Derived conclusions can be independently recomputed from an identified input
   corpus and implementation version.
7. Sensitive source material is not unnecessarily duplicated or exposed during
   provenance inspection.

## A12 — Verification-claim evidence hierarchy (NEW; clarifies A5/A9)
Six distinct evidence levels, never conflated:
1. An agent claiming verification.
2. A recorded verification command.
3. A recorded successful exit status.
4. Verification linked to a particular artifact or repository revision.
5. Evidence that the verification meaningfully exercises the requirement.
6. Independent acceptance of the artifact.
ARGUS must not repeat the verification weaknesses it diagnoses.

## A4 amendment — detector validation and maturity
- Ten labeled cases per detector are development evidence, NOT accuracy evidence:
  zero errors on 10 independent cases carries a one-sided 95% exact-binomial
  upper bound of ~25.9% (20→13.9%, 30→9.5%, 60→4.9%, 100→3.0%, 300→1.0%).
  Report the bound alongside any FP/FN claim.
- Layer A: deterministic synthetic fault injection with known-by-construction
  faults (unsatisfied completion claim; repeated unsuccessful tool sequence;
  failed verification then success claim; observable model fallback; receipt
  referring to nonexistent execution; duplicate event skewing token accounting;
  requirement omitted from post-compaction checkpoint; interrupted execution
  misclassified as completed) PLUS negative controls that resemble failures but
  are legitimate (intentional polling, valid retries vs real loop).
- Layer B: real-session evaluation. Labeling rubric fixed BEFORE reviewing
  detector predictions. Preserve original labels, adjudicated labels,
  disagreements, and supporting evidence. Three ground-truth states: confirmed
  positive / confirmed negative / INSUFFICIENT EVIDENCE — do not force binary.
  Report the proportion excluded for insufficient evidence.
- Layer C: genuinely independent holdout — operator-controlled cases withheld
  until freeze, independently prepared fixtures/labels, or precommitted
  generator with externally selected challenge seeds plus independent review of
  the generator. A holdout directory reserved by the implementing agent is
  organizational, not independence.
- Detector maturity classifications, never presented as interchangeable:
  Heuristic / Fixture-validated / Empirically-evaluated / Independently validated.
  A detector whose source evidence is inherently insufficient may remain
  Heuristic — that is an acceptable finding, not to be hidden behind a score.
- Repeated variations of one fixture are not independent representative samples
  without justification.

## A5 amendment — forensic reconstruction discipline
- Session-selection procedure established BEFORE tuning forensic functionality
  against examples; include materially different characteristics: ordinary
  completion, failure/interruption, delegation-heavy activity.
- Forensic questions with insufficient evidence receive an explicit unknown.
  ARGUS is evaluated on whether its answers are justified, not on answering
  every question affirmatively.

## A6 amendment — latency, cost and compaction semantics
- Four states, never conflated: Measured (directly recorded duration) /
  Derived (reconstructed from validated event boundaries) / Estimated (proxy
  signals) / Unavailable (no adequate observations).
- Unknown local-model cost is UNKNOWN, not zero.
- Compaction counters establish that compaction occurred; they do not establish
  precise timing, what was lost, or whether loss affected a later failure.
- A6 is not satisfied by displaying plausible-looking estimates where the
  required telemetry does not exist. Record the unmet component and its
  dependency on future instrumentation.
- Live Hermes instrumentation changes require separate authorization; prototype
  in isolated environments.

## D3 amendment — ingestion semantics (measured evidence, 2026-12-08)
Source facts established by inspection of the live source and producer code:
- messages.id is INTEGER PRIMARY KEY AUTOINCREMENT → identities stable and NOT
  reused after deletion (count 476,229 vs max id 485,086; 573 id gaps).
- The source is NOT append-only: 147 `UPDATE messages` sites in the producer
  tree (housekeeping rewrites timestamps, active/compacted flags) and 34
  `DELETE FROM messages` sites (orphan sweeps, auto-prune).
Consequences adopted as requirements:
- An id watermark alone detects new rows only. A reconciliation pass must detect
  updates and deletes (per-session message counts + content checksums; re-scan
  sessions whose checksums moved).
- Late-arriving records below the watermark and session-metadata changes
  independent of message ingestion are represented explicitly, not assumed away.
- Read transactions are chunked (reconnect per batch) so a long-running ARGUS
  read does not block production WAL checkpoints. The production source is not
  modified for ARGUS.
- Source records, canonical events, and individual tool invocations remain
  distinct entities.
- Do not claim exact incremental synchronization for unsupported source
  behaviors; represent the remaining uncertainty.

## Delegation reconciliation amendment (clarifies A5/A6; no single primary store)
- The five delegation sources represent different lifecycle stages: session
  ancestry (parent_session_id), worker execution lifecycle (worker_executions),
  async delegation lifecycle (async_delegations), spawn activity
  (spawn-ledger.json), recorded/derived hierarchy (spawn-trees/), and receipts
  (worker_receipts). No store is authoritative for all relationships.
- Verify producer relationships first: spawn-trees may be DERIVED from
  spawn-ledger, not independent corroboration.
- Relationship states: confirmed / corroborated / inferred / ambiguous /
  conflicting / unresolved. Categorical evidentiary status first; numerical
  confidence only once its interpretation is validated.
- Timestamp proximity alone, matching task descriptions alone, and equal id
  strings across namespaces are insufficient to confirm identity. A missing
  receipt does not establish execution failure. Multiple records of one
  execution must not multiply token consumption or completion counts.
- Report reconciliation coverage with meaningful denominators: confirmed,
  inferred candidates, unresolved, conflicts, orphans — per source and
  relationship type. An incomplete but truthful graph beats a complete-looking
  graph from unreliable joins.

## Change log
- v1.0 (2026-12-08): frozen baseline.
- v1.1 (2026-12-08, post-M1 consultation): A11, A12 added; A4/A5/A6 clarified;
  D3 ingestion-semantics amendment and delegation reconciliation amendment
  added. v1 preserved verbatim; no requirement weakened.

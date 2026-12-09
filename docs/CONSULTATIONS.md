# ARGUS Consultations Log

## M1 — 2026-12-08 (milestone 1: discovery + architecture + contract)
- Conversation: https://chatgpt.com/c/6b1896b6-8188-83ea-8347-1e58205330db
  (the origin thread in which ChatGPT took the independent-reviewer role)
- Packet: /Volumes/Auxilary/Hermes/chatgpt-consult/argus-milestone1/packet_m1.md
- Transport: chatgpt-consult browser bridge (unmetered), fired detached via
  consult_fire.sh; capture via the same job; chain_status in that out-dir.
- ACK token requested: ARGUS-M1-20261208 (binds capture to request).
## M1 findings (captured 2026-12-08 18:58 EST; ACK ARGUS-M1-20261208 verified)
Ruling: APPROVED WITH REQUIRED CONTRACT HARDENING. Architecture (SQLite, adapter
architecture, streaming ingestion, deterministic detectors, objective graders)
approved as-is; no migration or redesign justified by current evidence.

Reviewer's principal risk: ARGUS becoming technically functional but
ANALYTICALLY WRONG from incomplete/ambiguous/mis-correlated records — worse than
an incomplete dashboard. Required hardening, adopted as amendment v1.1
(docs/ACCEPTANCE_CONTRACT_v1_1_AMENDMENT.md):
- A11 evidentiary provenance + analytical validity; A12 verification-claim
  hierarchy (6 levels).
- Detector validation: 10 cases insufficient (95% one-sided binomial bound 25.9%
  at zero errors); layered A/B/C validation; 4-level maturity classification;
  insufficient-evidence cases preserved and reported.
- A5 selection procedure before tuning; explicit unknowns.
- A6 measured/derived/estimated/unavailable; unknown cost != zero; compaction
  counters establish occurrence only.
- D3: reviewer flagged rowid-reuse risk; my source inspection (same day) measured
  the actual lifecycle: AUTOINCREMENT ids stable and non-reused (476,229 rows vs
  max 485,086; 573 gaps) BUT source is not append-only (147 UPDATE sites,
  34 DELETE sites) → reconciliation pass required; chunked read transactions.
- Delegation: no single primary store; 6 relationship states; coverage
  denominators; no double counting; verify spawn-trees producer before trusting
  as corroboration.
- Evaluation: environment-grounded graders (no oracle model); grader validation
  table (known-correct pass / untouched fail / superficial fail / visible-only
  fail / accurate-partial / alternative-correct pass); scenario families:
  repository recovery, evidence reconciliation, long-horizon recovery.
- Integrity: preserve pre-consultation baseline (commit a911e68); record
  consult-driven changes separately; do not report ARGUS as entirely
  unassisted.
- Next consultation at next meaningful milestone; escalate only on significant
  new findings, not routine decisions.

## Consult-driven changes (separate from independent work)
- Amendment v1.1 (A11, A12, A4/A5/A6 clarifications, D3 + delegation
  reconciliation amendments) — reviewer-motivated.
- Reconciliation-pass design requirement — reviewer-motivated, source-verified
  by independent inspection (AUTOINCREMENT vs non-append-only).
- Delegation provider fix (delegation.provider custom→opencode-go): INDEPENDENT
  discovery (root cause = provider/base_url key mismatch: AI-rig key sent to zen
  endpoint), aligned with the operator's 2026-11-27 directive keeping workers on
  OpenCode Go Plus. Verified: config read-back + zen route HTTP 200 with minted
  key_cmd token and x-opencode-session header; end-to-end child probe
  deleg_f7e913a1 COMPLETED 2026-12-08 19:00 EST: "DELEGATION OK", 12.54 s,
  1 API call — delegation path verified through the real child route.

## Independent decisions preserved (pre-consultation, commit a911e68)
- D1–D7 architecture decisions; contract v1 freeze; TDD cycle 1; survey authorship.

# ARGUS

**Autonomous Reasoning, Governance & Understanding System** — execution intelligence
for a fleet of autonomous agents, beginning with Hermes.

[![tests](https://img.shields.io/badge/tests-8_passed-3ddc97)](docs/TEST_LOG.md)
[![dashboard](https://img.shields.io/badge/dashboard-live-4cc9f0)](https://haadesx.github.io/argus/)
[![contract](https://img.shields.io/badge/acceptance_contract-v1_%2B_v1.1-b388ff)](docs/ACCEPTANCE_CONTRACT_v1.md)
[![reviewed](https://img.shields.io/badge/milestone--1_review-approved_with_hardening-ffb454)](docs/CONSULTATIONS.md)
[![python](https://img.shields.io/badge/python-3.12-blue)]()

![ARGUS dashboard](docs/screenshot.png)

## What this is

ARGUS ingests the heterogeneous execution records an autonomous agent ecosystem
leaves behind — session databases, action ledgers, cron stores, verification
databases, spawn records — normalizes them into a single uncertainty-aware event
store, and from that store reconstructs sessions and delegation trees, answers
forensic questions with cited evidence, detects failure patterns with measured
false-positive/false-negative rates, evaluates models *through their harnesses*
rather than static question sets, and issues recommendations that carry their own
evidence, limitations and confidence.

It is not a dashboard demonstration. The acceptance contract is frozen
(`docs/ACCEPTANCE_CONTRACT_v1.md`) with a versioned post-review amendment
(`docs/ACCEPTANCE_CONTRACT_v1_1_AMENDMENT.md`); every quantitative claim in this
repository traces to a reproducible measurement recorded in `docs/TEST_LOG.md`.

## Live dashboard

**https://haadesx.github.io/argus/** — served by GitHub Pages from `docs/`.
Every number on it is read from the ingested store at generation time; the page
carries a REAL-DATA provenance label and contains no synthetic examples.
Regenerate locally with `python3 argus/report.py`.

## Measured status (2026-12-08)

| Claim | Value | Evidence |
|---|---|---|
| Events ingested from live Hermes `state.db` | 20,000 messages, 578 sessions | `data/argus.sqlite`, dashboard |
| Ingestion throughput (warm 20k sample) | 5,529 events/s, 33 MB RSS | `docs/TEST_LOG.md` |
| Idempotency | re-run: 0 inserted / 20,000 duplicates | `docs/TEST_LOG.md` |
| Test suite | 8 passed | `pytest tests` |
| Source lifecycle | ids AUTOINCREMENT-stable; source NOT append-only (147 UPDATE / 34 DELETE sites) | `docs/ACCEPTANCE_CONTRACT_v1_1_AMENDMENT.md` (D3) |
| Independent review | milestone 1: approved with required contract hardening | `docs/CONSULTATIONS.md` |

## Repository layout

```
argus/                 the system
  model.py             canonical Event model (uncertainty as first-class data)
  store.py             SQLite normalized store; idempotent upserts; watermarks
  ingest.py            streaming ingestion engine (resume-after-kill)
  sources/             pluggable source adapters (hermes state.db messages)
  report.py            dashboard generator over the real store
tests/                 pytest suite (RED→GREEN evidence in docs/TEST_LOG.md)
docs/                  acceptance contract + amendment, discovery record,
                       architecture, test log, consultations, attribution,
                       index.html (live dashboard), screenshot.png
research/              platform & literature survey (reuse-vs-rebuild)
BRIEF-STATE.md         durable project state — read first, updated last
scripts/               operational scripts (real-data smoke ingestion)
```

## Quickstart

```bash
python3 -m pytest tests -q                 # 8 passed
python3 scripts/smoke_real_ingest.py       # ingest live state.db (read-only)
python3 argus/report.py                    # regenerate docs/index.html
```

Ingestion is read-only against the source systems; ARGUS writes only inside its
own workspace.

## Reviewer guide

Ordered reading for an independent reviewer:

1. `BRIEF-STATE.md` — where the project stands and how to continue it.
2. `docs/ACCEPTANCE_CONTRACT_v1.md` + `docs/ACCEPTANCE_CONTRACT_v1_1_AMENDMENT.md`
   — the frozen requirements and the post-review hardening (A11 provenance,
   A12 verification hierarchy, detector-validation layers, D3 reconciliation).
3. `docs/DISCOVERY.md` — measured inventory of the evidence sources.
4. `docs/TEST_LOG.md` — RED/GREEN evidence, real-data smoke, deviations.
5. `docs/CONSULTATIONS.md` — reviewer verdicts; consult-driven changes kept
   separate from independent work; pre-review baseline commit cited.
6. `docs/MODEL_ATTRIBUTION.md` — who did what, including failed and fixed routes.
7. `research/platform_survey.md` — what existing platforms cover and where they
   fall short for this use case.

## Known limitations (current, honest)

- Ingestion covers the messages source only; sessions/ledger/cron/verification/
  spawn sources are next.
- Failure detectors, performance analytics, evaluation scenarios and the
  recommendation engine are specified in the contract but not yet built.
- Cost telemetry is sparse for locally-served models; unknown cost is reported
  as unknown, never as zero.

## License & privacy

© Varesh Patel — no license grant yet. The public repository contains code,
contracts and measurements; no credentials. The published dashboard embeds
message excerpts from the first 20,000 rows of Hermes history (work and personal
sessions alike); flip the repository private if that becomes undesirable.

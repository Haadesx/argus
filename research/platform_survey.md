# ARGUS Platform & Literature Survey — 2026-12-08

Authored in-session by the primary executing model (Qwen4 35B). The delegated
deepseek-v4.1-flash child failed with HTTP 401 (opencode-zen route rejects the
configured key; direct DeepSeek key is live but serves only deepseek-flash /
deepseek-v4-pro — see docs/MODEL_ATTRIBUTION.md). Every claim below cites a URL
retrieved 2026-12-08; inference is labeled INFERRED.

## 1. Agent-observability platforms (2026 landscape)

| Platform | License / self-host | Instrumentation model | Eval story | Notes for ARGUS |
|---|---|---|---|---|
| OpenLIT | Apache-2.0, self-host (Docker/Helm) | OTel-native; every span/metric standard OTLP; covers coding agents + MCP | LLM-as-judge evals, guardrails, model comparison (OpenGround) | Closest open analogue: self-hosted, OTel, agent+GPU monitoring; ClickHouse backend |
| LangSmith | Proprietary; self-host = Enterprise | LangChain/LangGraph-deepest; OTel ingestion possible | Dual-mode (offline + online) evals, datasets | Trace depth outside LangChain thinner; seats+traces metered separately |
| Langfuse | MIT core (+commercial); self-host first-class | App-side tracing, OTel ingestion v3+ | Managed LLM-as-judge + code evaluators on live observations; annotation queues on same data model as traces | ClickHouse acquired it Jan 2026; self-host ops = ClickHouse+Postgres+Redis+object storage; SDKs Python/TS only |
| Arize Phoenix / AX | Elastic License 2.0; free self-host | OTel via OpenInference | Span-level online evals since July (2026) | OTel portability exemplar |
| Braintrust | Proprietary; hybrid/enterprise | OTel ingestion | Offline experiments first; eval-gated CI | Eval-first managed workflow |
| Comet Opik | Apache-2.0, self-host | OTel-compatible | Tracing + evals | — |
| AgentOps | MIT SDK | Agent-native traces (hierarchical spans), time-travel/waterfall replay | Tracing/replay centered, NOT scoring | SDK had no release since Aug 2025 as frameworks moved to OTel |
| W&B Weave / Datadog LLM Obs / Maxim / Galileo | Proprietary SaaS | SDK/agent paths | Various | Fit only if already on that stack |
| Helicone | — | Proxy | — | Maintenance mode since Mar 2026 (per agnost.ai) — avoid as a bet |
| Laminar | Apache-2.0 | OTel | Automatic checks on every trace | Small but active |

Sources: https://openlit.io/guides/best-ai-agent-observability-platforms ;
https://www.splunk.com/en_us/blog/learn/best-agent-observability-platforms.html ;
https://www.vellum.ai/blog/best-ai-agent-observability-tools ;
https://agnost.ai/blog/agentops-alternatives/ ;
https://mlflow.org/articles/braintrust-vs-langsmith-vs-langfuse-agent-observability/

Cross-cutting facts that matter for ARGUS:
- OTel GenAI semantic conventions are still **Development** status; Splunk advises
  favoring platforms that support both OTel GenAI and OpenInference. INFERRED
  consequence: adopt GenAI attribute *naming* in the canonical Event for portability,
  but do not adopt a running collector for post-hoc forensics.
- Metering units differ per vendor (span / observation / score / seat / GB) —
  cross-platform cost comparison is apples-to-oranges (Vellum).
- Retention windows on entry tiers run 7–30 days (Vellum) — our A1/A6 need
  permanent local retention; another reason the store is ours.
- EU AI Act Art. 50 transparency obligations apply since 2026-08-02 (Splunk) —
  compliance note only, no design impact.

## 2. Distributed tracing as a model for forensics
- OTel trace/span hierarchy + AgentOps-style "traces collect hierarchical spans
  for agents, LLM calls, tools" with waterfall time-travel replay (splunk.com;
  agnost.ai) is the right *shape* for ARGUS timelines: session = trace,
  turn/tool call = span, parent/child = delegation edge.
- What tracing systems do NOT give us: cross-source reconciliation of
  post-hoc records (SQLite/JSONL), uncertainty flags, per-task cost attribution,
  and failure FP/FN measurement. INFERRED: borrow the shape, rebuild the semantics.

## 3. Agent-evaluation frameworks and their grader designs
- SWE-bench family: graded by repository test suite; SWE-bench Verified = 500
  hand-validated instances; OpenAI recommended retiring Verified (Feb 2026) after
  an audit found 59.4% of audited problems had flawed tests; contamination: ~19.78%
  of top-30 "solved" cases semantically incorrect; Berkeley RDI exploit agent hit
  100% via a conftest.py pytest hook (answers reachable in-environment).
  Sources: https://www.honeyhive.ai/learn/agent-benchmarks ;
  https://rdi.berkeley.edu/blog/trustworthy-benchmarks-cont/ ;
  https://medium.com/@allahverdiyev.tural/beyond-swe-bench-how-to-actually-evaluate-ai-coding-agents-in-2026-8233940530f1
- tau-bench / tau2-bench: simulated user + domain APIs; graded by final database
  state vs goal state; reports **pass^k** across repeated trials (reliability, not
  just capability). Source: https://prefactor.tech/learn/agent-benchmarks ;
  honeyhive.ai (table).
- WebArena: 812 tasks; THREE grader kinds (exact match / required content /
  GPT-4 judge) + programmatic site-state checks; deliberately unachievable tasks
  with "N/A" answers to punish unfounded claims. Source: honeyhive.ai.
- GAIA: 466 questions; 300 answers withheld for the public leaderboard (holdout
  by construction). Source: honeyhive.ai.
- OSWorld: 369 tasks, execution-based scripts on VM result state; exploit found
  via VM state manipulation + public gold files. Sources: honeyhive.ai; rdi.berkeley.edu.
- AgentBench: 8 environments, score weighted by reciprocal of average model score
  so easy environments don't dominate. Source: honeyhive.ai.
- BrowseComp: 1,266 questions written backwards from seed facts (short checkable
  answers, hard to find); baselines GPT-4o 0.6% → Deep Research 51.5%. Source: honeyhive.ai.
- Claw-SWE-Bench (arXiv 2606.12344): evaluates **harnesses**, not just models —
  adapter protocol unifies 7 harnesses × 3 models; reports task resolved rate,
  API cost, average runtime together; substantial success-rate differences across
  harnesses with the model held fixed; Lite subset (80 instances) for cheap
  iteration. Source: https://arxiv.org/html/2606.12344v2
- Berkeley RDI "How We Broke Top AI Agent Benchmarks": seven exploit patterns;
  checklist = keep answers secret, held-out evaluation, versioned/retired
  benchmarks. Source: rdi.berkeley.edu (same as above).
- Resource-aware evals: SWE-Effi (arXiv 2509.09853), Holistic Agent Leaderboard
  (Kapoor et al., ICLR 2026), METR time-horizon — cited inside Claw-SWE-Bench
  refs; relevant to ARGUS A6 (cost/runtime per outcome).

## 4. Failure taxonomies and long-horizon reliability literature
- "A Taxonomy of Failure Modes for Production LLM Agents" (ResearchGate
  411131252): five complementary dimensions incl. grounding-fidelity failure and
  tool-invocation failure. https://www.researchgate.net/publication/411131252_A_Taxonomy_of_Failure_Modes_for_Production_LLM_Agents
- AFT-32 (SSRN 7248799): 32 failure modes across eight families (intent/spec,
  perception/state, …). https://papers.ssrn.com/sol3/Delivery.cfm?abstractid=7248799
- Six-cluster synthesis (tool invocation, planning/constraint satisfaction,
  long-horizon degradation, multi-agent, …): https://caitech.eu/en/articles/llm-agent-failure-taxonomy-six-clusters-engineers-must-track/
- arXiv 2609.05510 "Reliability Engineering for Persistent Agent Memory":
  months-long projects fail mostly via MEMORY failures, not reasoning: (1)
  compaction summarizes away connective tissue, (2) context degradation,
  (3) context-clash/irrelevant context hurts, (4) the meta-failure — the memory
  system degrades QUIETLY while everyone trusts it; prescription §3.5: continuity
  must be a shipped artifact the workflow forcibly revisits, not a habit.
  https://arxiv.org/html/2609.05510v1
- GovDecay (arXiv 2606.22528): compaction silently erases standing safety
  constraints over long horizons (cited in 2609.05510).
- Context-rot evidence: Chroma (performance degrades as input tokens grow across
  all major models; NIAH under-tests real semantic retrieval); Databricks (retrieval
  correctness falls ~32k on Llama 3.1 405B); o3 98.1→64.1 on distributed-info
  tasks (avg −39%); Anthropic: context editing cut tokens 84% in a 100-turn eval,
  +29% alone, +39% with memory tool; Cognition: off-the-shelf summarization does
  NOT reliably preserve decisions — fine-tuned compaction model needed.
  https://www.digitalapplied.com/blog/context-engineering-agent-reliability-playbook-2026
- Four context failure modes (poisoning / distraction / clash / accumulation)
  with detection signals — same source (digitalapplied.com), citing Breunig,
  Gemini 2.5 tech report, Berkeley FC Leaderboard, arXiv 2505.06120.
- Delegation economics: single-agent with direct tool calls = subagents are pure
  overhead; 10+ subagents with divided responsibilities = isolation pays (same
  source §07). INFERRED for ARGUS A6: "delegation effectiveness" metric must be
  per-workload, matching this boundary.

## 5. Reuse vs rebuild (recommendation per ARGUS component)
- Ingestion/normalization: **REBUILD.** No platform ingests post-hoc heterogeneous
  local stores (SQLite/JSONL); they instrument in-process via SDK or proxy.
  REUSE: OTel GenAI attribute naming for the canonical Event schema.
- Store: **REBUILD (SQLite).** Langfuse/OpenLIT chose ClickHouse for volume; if
  A2 measurements fail on SQLite, ClickHouse is the pre-validated migration path
  (evidence: both platforms run production traces on it).
- Tracing semantics: **REUSE the shape** (trace/span/session hierarchy,
  waterfall replay), **REBUILD the semantics** (cross-source reconciliation,
  quality flags, per-task attribution).
- Failure detectors: **REBUILD**, informed by the taxonomies above (map ARGUS's
  12 classes onto AFT-32 families and the 2609.05510 memory-failure kinds; the
  "quiet meta-failure" class is NOT in our current taxonomy — candidate addition
  for contract v2: memory_infra_silent_degradation). FP/FN harness: **REBUILD**
  (nothing published does labeled-case FP/FN for detectors); borrow tau-bench
  pass^k for reliability reporting.
- Evaluation framework: **REBUILD the runner, REUSE the design patterns** —
  objective graders (repo tests / final-state / execution scripts), mixed grader
  kinds + N/A unachievable tasks (WebArena), withheld answers (GAIA 300/466),
  harness×model pair reporting with cost+runtime (Claw-SWE-Bench), Lite subset
  for iteration, contamination audits (RDI checklist: secret answers, holdouts,
  versioned benchmarks).
- UI: **REBUILD**; borrow AgentOps waterfall/time-travel view for timelines.
- Cost/latency analytics: **REBUILD** (vendor metering units are incomparable;
  per-task attribution is our requirement, theirs is per-span).

## 6. Open questions for the project owner (carried to the M1 consult)
1. Adopt OTel GenAI attribute names in the Event schema now (cheap portability)
   or keep our names and map at export?
2. Should the failure taxonomy absorb the "quiet memory-infra degradation" class
   (2609.05510) before detectors are built?
3. Eval scenarios: do we commit to harness×model pair reporting (Claw-SWE-Bench
   style, cost+runtime included) as the A7 output format?

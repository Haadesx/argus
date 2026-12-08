# ARGUS Model Attribution Log

Rule: no silent substitution of a stronger external model for substantive work.
Every model that touches the project is recorded here with role and contribution.

| Date | Model | Route | Role | Work contributed | Changed outcome? |
|---|---|---|---|---|---|
| 2026-12-08 | qwen4-35b-uncensored-basalt (Qwen4 35B) | ai-rig Basalt :8096/:11500, 262K ctx | PRIMARY EXECUTING AGENT | discovery, architecture, acceptance contract, all implementation, tests, this log | n/a (baseline) |
| 2026-12-08 | deepseek-v4.1-flash | delegate_task subagent (default profile route) | literature/platform survey only | web survey of observability platforms + eval frameworks → research/platform_survey.md | pending child report; survey informs D-decisions but implementation stays Qwen4-authored |
| 2026-12-08 | ChatGPT (reviewer) | chatgpt-consult browser bridge | INDEPENDENT REVIEWER (mission §13) | milestone-1 review of discovery/architecture/contract; findings logged in docs/CONSULTATIONS.md | to be determined per consult |

Notes:
- Subagents inherit deepseek-v4.1-flash in this install (default delegation mode);
  used only for research sweeps, never for substantive implementation.
- ChatGPT is reviewer, not implementer; consult-driven changes are recorded
  separately in docs/CONSULTATIONS.md and in the contract change log.

# Multi-Agent Operating Protocol (Sanitized Open-Source Reference v5.1)

This document defines a lightweight, file-based governance protocol for running ephemeral multi-agent sessions safely and reproducibly.

## 1. Core Roles
- **Planner**: Evaluates task complexity, selects the minimum number of agent tiers (default 1; split at most 2 stages when heavy low-skill labor mixes with high-difficulty reasoning), writes a **read-only Continuation Plan**, and emits only the Stage 1 dispatch.
- **Worker**: Runs in a short-lived window. Reads `PROJECT_SPEC.md`, the Continuation Plan, and the latest two handoff slips; executes Stage `N`; writes deliverables; logs a 4-line handoff slip; and dynamically generates the Stage `N+1` dispatch.
- **Cross-Model Reviewer**: An independent model family invoked in single-turn mode at critical milestones to audit logic, risks, and assumptions.

## 2. The 4-Line Handoff Slip Contract
Upon first substantive progress or file modification, the worker creates a single slip named:
`YYYYMMDD-HHMM_<AgentName>_<ShortTopic>.md`

It must contain exactly four structured fields:
1. `Signature` (`落款`): `YYYY-MM-DD HH:MM | AgentName | Green/Red Status | Next Owner`
2. `Done` (`做了`): Status tag `[S<N>=DONE|WARN|FAIL|BLOCKED]` + concrete outputs & paths
3. `Next` (`下一步`): Exact next action or dispatch filename
4. `NextCheck` (`下次看`): Target review date, trigger condition, or `IDLE`

**Immutability Rule**: A worker may update only the slip created in its own window. It must never overwrite the master Continuation Plan or another agent's handoff slip.

## 3. Chained Dynamic Dispatch
When Stage `N` finishes, the worker inspects the Continuation Plan and creates:
`YYYYMMDD-HHMM_TO_<NextAgent>_<StageID>_<ShortTopic>.md`

Every dispatch must specify:
- Trigger condition & prerequisite file paths
- Objective acceptance criteria (pass/fail verifiable)
- Explicit red lines (read-only paths, no fabricated data, no credential exposure)

## 4. Safety, Offloading & Stop-Loss Guardrails
- **Heavy-Labor Offload**: High-token, low-difficulty tasks (bulk file scans, format conversion, repetitive scraping) must be offloaded immediately to a local automation worker.
- **2-Round Stop-Loss**: If the exact same bug or blocker fails 2 consecutive attempts, stop immediately, log exact error traces, and escalate to a stronger model.
- **Non-Destructive Cleanup**: Never permanently delete files; move obsolete artifacts to a staging `_to_delete/` folder and keep timestamped backups in `_backup/` before modifying key deliverables.
- **Zero-Secret Rule**: Never store API keys, passwords, tokens, or personal ID numbers in Markdown slips, dispatches, or repositories.

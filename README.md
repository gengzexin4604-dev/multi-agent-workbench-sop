# Multi-Agent Workbench SOP (`multi-agent-workbench-sop`)

> **A lightweight, file-driven operating protocol & CLI toolkit for coordinating multiple AI agents (planners, workers, and cross-model reviewers) with strict handoff traceability, cost-aware routing, and zero-dependency validation.**
>
> 一套轻量级、文件驱动的多智能体（规划者 / 工作者 / 跨模型审核者）协同作业规范与 CLI 工具包，内置标准化交接条、链式派单、成本路由与脱敏防泄漏校验。

---

## Why This Project? / 解决什么问题？

When running complex workflows across multiple LLM terminals (e.g., cloud reasoning models, local IDE agents, and CLI automation workers), teams routinely hit four failure modes:
1. **Context loss across ephemeral chat windows** — long sessions degrade, while fresh sessions lose state.
2. **Quota & cost blowups** — expensive frontier models get wasted on low-difficulty batch tasks.
3. **Silent drift & unverified edits** — agents overwrite shared plans or hallucinate completion without verifiable artifacts.
4. **Infinite retry loops** — a single bug burns 10 turns instead of triggering stop-loss escalation.

`multi-agent-workbench-sop` solves this with a **pure-Markdown, Git-friendly control plane** plus a **zero-dependency Python CLI validator**.

---

## Architecture / 协同架构

```mermaid
flowchart TD
    P[Planner / 资源规划者] -->|1. Read-Only Plan + Stage 1 Dispatch| W1[Worker 1 / 执行端 A]
    W1 -->|2. Write Deliverable + 4-Line Handoff Slip| V[CLI Validator / 自动化校验]
    V -->|Pass: Schema & Secret Check| R{Critical Milestone?}
    R -->|Yes| REV[Cross-Model Reviewer / 异族模型审核]
    R -->|No| D2[Auto-Generate Next Dispatch / 链式动态派单]
    REV -->|Approved / Revised| D2
    D2 --> W2[Worker 2 / 执行端 B]
    W1 -.->|Heavy Low-Skill Labor| OFF[Offload Queue / 苦力卸载队列]
    W1 -.->|2-Round Same Bug| STOP[Stop-Loss Escalation / 止损换强模型]
```

---

## Core Engineering Patterns / 核心工程机制

| Mechanism | Description |
| :--- | :--- |
| **4-Line Handoff Slip** | Every active window writes exactly one 4-line status slip (`Signature / Done / Next / Review Date`) and never modifies another agent's slip or the read-only master plan. |
| **Chained Dynamic Dispatch** | Upon finishing Stage `N`, the worker reads the master plan and generates a self-contained dispatch file for Stage `N+1` based on actual outputs. |
| **2-Round Stop-Loss** | If the same bug or blocker fails 2 consecutive rounds, execution halts immediately, logs exact errors, and escalates to a stronger tier. |
| **Cost-Aware Task Routing** | Splits heavy/low-difficulty labor (batch file ops, formatting, scraping) onto low-cost local workers while reserving frontier models for architecture and cross-model review. |
| **Automated Leak & Schema Guard** | `validate_handoff.py` enforces naming conventions, required fields, status tags (`[S1=DONE|WARN|FAIL|BLOCKED]`), and scans for accidental API key / credential leaks before commits. |

---

## Quick Start / 快速上手

Requires **Python 3.9+** (standard library only, zero external `pip` dependencies).

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/multi-agent-workbench-sop.git
cd multi-agent-workbench-sop

# 2. Validate the included sample workspace
python scripts/validate_handoff.py sample_workspace/project_alpha

# 3. Export a JSON audit report
python scripts/validate_handoff.py sample_workspace/project_alpha --json

# 4. Run the cost-aware model router demo
python scripts/cost_router_demo.py --task-type architecture --complexity high
python scripts/cost_router_demo.py --task-type batch_cleanup --complexity low
```

---

## Repository Structure / 目录结构

```text
multi-agent-workbench-sop/
├── README.md                          # Bilingual overview & architecture
├── LICENSE                            # MIT License
├── .gitignore                         # Ignores secrets, caches, local state
├── config.example.json                # Placeholder config template (no real keys)
├── sop/
│   └── protocol_v5.md                 # Full Multi-Agent Operating Protocol (sanitized)
├── scripts/
│   ├── validate_handoff.py            # Handoff slip, dispatch & secret-leak CLI validator
│   └── cost_router_demo.py            # Cost-aware multi-model routing simulator
└── sample_workspace/
    └── project_alpha/                 # Runnable synthetic project example
        ├── PROJECT_SPEC.md
        ├── CONTINUATION_PLAN.md
        ├── 20261226-1000_WorkerA_stage1_done.md
        └── 20261226-1005_TO_WorkerB_S2_pipeline_build.md
```

---

## Sample Benchmark (Synthetic Workload) / 脱敏路由对比示例

| Workload Type | Recommended Tier | Relative Cost | Fallback Trigger |
| :--- | :--- | :--- | :--- |
| Batch formatting / file cleanup | Local Automation Worker | `1x` (Lowest) | Schema validation failure |
| Structured research & planning | Mid-tier Cloud Reasoning | `3x` | 2-round unresolved conflict |
| Cross-model red-team review | Independent Frontier Model | `5x` (Single-turn) | High-stakes deliverable gate |

---

## Roadmap / 后续演进

- [x] File-driven Multi-Agent SOP specification (`sop/protocol_v5.md`)
- [x] Zero-dependency Python CLI validator & secret-leak scanner
- [x] Cost-aware routing simulator
- [ ] Wrap `validate_handoff.py` as a lightweight **MCP (Model Context Protocol) Server** so any MCP-compatible agent can call `validate_workspace()` natively.

---

## License

MIT License — see [LICENSE](LICENSE).

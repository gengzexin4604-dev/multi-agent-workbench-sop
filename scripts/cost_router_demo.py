#!/usr/bin/env python3
"""
Cost-Aware Multi-Model Routing Simulator (Zero-Dependency CLI)

Demonstrates deterministic routing across agent tiers based on task type,
complexity, and sensitivity, while enforcing 2-round stop-loss escalation
and heavy-labor offloading.

Usage:
  python scripts/cost_router_demo.py --task-type architecture --complexity high
  python scripts/cost_router_demo.py --task-type batch_cleanup --complexity low --json
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class RoutingDecision:
    task_type: str
    complexity: str
    primary_tier: str
    relative_cost_unit: float
    rationale: str
    fallback_tier: str
    stop_loss_rule: str


ROUTING_TABLE = {
    ("batch_cleanup", "low"): RoutingDecision(
        task_type="batch_cleanup",
        complexity="low",
        primary_tier="Local Automation Worker (Script / Lightweight Model)",
        relative_cost_unit=1.0,
        rationale="High-volume, low-reasoning file operations should never burn frontier reasoning quotas.",
        fallback_tier="Mid-tier Cloud Worker (for edge-case script debugging)",
        stop_loss_rule="Abort after 2 failed script runs; log stderr and escalate.",
    ),
    ("research", "medium"): RoutingDecision(
        task_type="research",
        complexity="medium",
        primary_tier="Mid-tier Cloud Reasoning Agent (with Web Search)",
        relative_cost_unit=3.0,
        rationale="Balances multi-source synthesis speed with low token overhead.",
        fallback_tier="Frontier Reasoning Model (single-turn audit)",
        stop_loss_rule="Mark unresolved external facts as UNVERIFIED after 2 focused queries.",
    ),
    ("architecture", "high"): RoutingDecision(
        task_type="architecture",
        complexity="high",
        primary_tier="Frontier Reasoning Agent + Independent Cross-Model Reviewer",
        relative_cost_unit=5.0,
        rationale="High-leverage design decisions benefit from single-turn cross-model red-teaming.",
        fallback_tier="Human-in-the-Loop Decision Gate",
        stop_loss_rule="Halt if reviewer flags blocking structural conflicts; resolve before coding.",
    ),
    ("review", "high"): RoutingDecision(
        task_type="review",
        complexity="high",
        primary_tier="Independent Cross-Model Reviewer (Single-Turn Mode)",
        relative_cost_unit=4.5,
        rationale="Avoids self-confirmation bias by auditing outputs with a different model family.",
        fallback_tier="Human-in-the-Loop Sign-Off",
        stop_loss_rule="Summarize raw logs >4KB before review to keep single-turn token cost bounded.",
    ),
}


def route_task(task_type: str, complexity: str) -> RoutingDecision:
    key = (task_type, complexity)
    if key in ROUTING_TABLE:
        return ROUTING_TABLE[key]

    if complexity == "low":
        return RoutingDecision(
            task_type=task_type,
            complexity=complexity,
            primary_tier="Local Automation Worker",
            relative_cost_unit=1.0,
            rationale="Default low-complexity tasks to local zero-cost/low-cost automation.",
            fallback_tier="Mid-tier Cloud Reasoning Agent",
            stop_loss_rule="Escalate after 2 consecutive failures.",
        )

    return RoutingDecision(
        task_type=task_type,
        complexity=complexity,
        primary_tier="Mid-tier Cloud Reasoning Agent",
        relative_cost_unit=3.0,
        rationale="Balanced default tier for general engineering tasks.",
        fallback_tier="Frontier Reasoning Agent",
        stop_loss_rule="Escalate after 2 consecutive unresolved rounds.",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Cost-aware multi-model routing simulator.")
    parser.add_argument(
        "--task-type",
        choices=["batch_cleanup", "research", "architecture", "review"],
        required=True,
        help="Category of task to route",
    )
    parser.add_argument(
        "--complexity",
        choices=["low", "medium", "high"],
        required=True,
        help="Estimated reasoning complexity",
    )
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output decision as JSON")
    args = parser.parse_args()

    decision = route_task(args.task_type, args.complexity)
    if args.as_json:
        print(json.dumps(asdict(decision), ensure_ascii=False, indent=2))
    else:
        print("=== Cost-Aware Routing Decision ===")
        print(f"Task       : {decision.task_type} ({decision.complexity})")
        print(f"Primary    : {decision.primary_tier}")
        print(f"Cost Unit  : {decision.relative_cost_unit}x")
        print(f"Rationale  : {decision.rationale}")
        print(f"Fallback   : {decision.fallback_tier}")
        print(f"Stop-Loss  : {decision.stop_loss_rule}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

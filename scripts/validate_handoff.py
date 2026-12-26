#!/usr/bin/env python3
"""
Multi-Agent Workbench Handoff & Dispatch Validator (Zero-Dependency CLI)

Validates a project workspace against the Multi-Agent Operating Protocol:
  1. Checks presence of PROJECT_SPEC.md / 项目说明.md and Continuation Plan.
  2. Validates 4-line handoff slip format & required status tags ([S1=DONE|WARN|FAIL|BLOCKED]).
  3. Validates chained dispatch naming conventions & required sections.
  4. Scans all Markdown files for accidental secret / credential leaks.

Usage:
  python scripts/validate_handoff.py sample_workspace/project_alpha
  python scripts/validate_handoff.py sample_workspace/project_alpha --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Any

HANDOFF_NAME_RE = re.compile(r"^\d{8}-\d{4}_(?!TO_|给)[^_]+_.+\.md$")
DISPATCH_NAME_RE = re.compile(r"^\d{8}-\d{4}_(TO_|给)[^_]+_[A-Za-z0-9]+_.+\.md$")
STATUS_TAG_RE = re.compile(r"\[[A-Za-z0-9]+=(DONE|WARN|FAIL|BLOCKED)\]")

# Common secret patterns to guard against accidental public commits
SECRET_PATTERNS = [
    ("OpenAI/Anthropic-style Key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("AWS Access Key ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub Personal Token", re.compile(r"\bghp_[A-Za-z0-9]{30,}\b")),
    ("Generic Bearer/API Secret", re.compile(r"(?i)(api[_-]?key|secret[_-]?key|password)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{16,}['\"]?")),
]

REQUIRED_SLIP_KEYS = [
    ("Signature", ("Signature:", "落款：")),
    ("Done", ("Done:", "做了：")),
    ("Next", ("Next:", "下一步：")),
    ("NextCheck", ("NextCheck:", "下次看：")),
]


def scan_secrets(file_path: Path, text: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []
    for line_no, line in enumerate(text.splitlines(), start=1):
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(line):
                findings.append(
                    {
                        "file": file_path.name,
                        "line": line_no,
                        "type": label,
                    }
                )
    return findings


def validate_handoff_slip(file_path: Path, text: str) -> List[str]:
    issues: List[str] = []
    non_empty_lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if len(non_empty_lines) != 4:
        issues.append(f"Expected exactly 4 non-empty lines, found {len(non_empty_lines)}.")

    for field_name, prefixes in REQUIRED_SLIP_KEYS:
        if not any(ln.startswith(prefixes) for ln in non_empty_lines):
            issues.append(f"Missing required field '{field_name}' ({' / '.join(prefixes)}).")

    if not STATUS_TAG_RE.search(text):
        issues.append("Missing machine-readable status tag like [S1=DONE] or [C2=WARN].")

    return issues


def validate_dispatch(file_path: Path, text: str) -> List[str]:
    issues: List[str] = []
    lower = text.lower()
    if "acceptance" not in lower and "验收" not in text:
        issues.append("Dispatch is missing an Acceptance Criteria / 验收标准 section.")
    if "prerequisite" not in lower and "前置" not in text:
        issues.append("Dispatch is missing Prerequisite Paths / 前置依赖.")
    return issues


def validate_workspace(workspace_dir: Path) -> Dict[str, Any]:
    if not workspace_dir.exists() or not workspace_dir.is_dir():
        raise FileNotFoundError(f"Workspace directory not found: {workspace_dir}")

    md_files = sorted(workspace_dir.glob("*.md"))
    names = {f.name for f in md_files}

    has_spec = any(n in names for n in ("PROJECT_SPEC.md", "项目说明.md"))
    has_plan = any("PLAN" in n.upper() or "延续计划单" in n for n in names)

    handoff_results: List[Dict[str, Any]] = []
    dispatch_results: List[Dict[str, Any]] = []
    secret_findings: List[Dict[str, Any]] = []

    for f in md_files:
        text = f.read_text(encoding="utf-8")
        secret_findings.extend(scan_secrets(f, text))

        if DISPATCH_NAME_RE.match(f.name):
            issues = validate_dispatch(f, text)
            dispatch_results.append({"file": f.name, "passed": len(issues) == 0, "issues": issues})
        elif HANDOFF_NAME_RE.match(f.name):
            issues = validate_handoff_slip(f, text)
            handoff_results.append({"file": f.name, "passed": len(issues) == 0, "issues": issues})

    overall_pass = (
        has_spec
        and has_plan
        and len(secret_findings) == 0
        and all(item["passed"] for item in handoff_results)
        and all(item["passed"] for item in dispatch_results)
    )

    return {
        "workspace": str(workspace_dir),
        "overall_status": "PASS" if overall_pass else "FAIL",
        "checks": {
            "project_spec_present": has_spec,
            "continuation_plan_present": has_plan,
            "handoff_slips_checked": len(handoff_results),
            "dispatches_checked": len(dispatch_results),
            "secret_leaks_detected": len(secret_findings),
        },
        "handoff_slips": handoff_results,
        "dispatches": dispatch_results,
        "secret_findings": secret_findings,
    }


def print_human_report(report: Dict[str, Any]) -> None:
    print(f"=== Multi-Agent Workspace Audit: {report['overall_status']} ===")
    print(f"Target: {report['workspace']}")
    c = report["checks"]
    print(f"- Project Spec present      : {'OK' if c['project_spec_present'] else 'MISSING'}")
    print(f"- Continuation Plan present : {'OK' if c['continuation_plan_present'] else 'MISSING'}")
    print(f"- Handoff slips checked     : {c['handoff_slips_checked']}")
    print(f"- Dispatches checked        : {c['dispatches_checked']}")
    print(f"- Secret leaks detected     : {c['secret_leaks_detected']}")

    for item in report["handoff_slips"]:
        mark = "PASS" if item["passed"] else "FAIL"
        print(f"  [Handoff {mark}] {item['file']}")
        for issue in item["issues"]:
            print(f"      -> {issue}")

    for item in report["dispatches"]:
        mark = "PASS" if item["passed"] else "FAIL"
        print(f"  [Dispatch {mark}] {item['file']}")
        for issue in item["issues"]:
            print(f"      -> {issue}")

    for leak in report["secret_findings"]:
        print(f"  [SECRET LEAK] {leak['file']}:{leak['line']} ({leak['type']})")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Multi-Agent Workbench handoff slips and dispatches.")
    parser.add_argument("workspace", type=Path, help="Path to the project workspace directory")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output audit report as JSON")
    args = parser.parse_args()

    try:
        report = validate_workspace(args.workspace)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print_human_report(report)

    return 0 if report["overall_status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

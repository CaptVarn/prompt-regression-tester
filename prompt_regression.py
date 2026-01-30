#!/usr/bin/env python3
"""
prompt-regression-tester

Runs a suite of prompt test cases and checks outputs against:
- required phrases (must_contain)
- forbidden phrases (must_not_contain)
- length bounds (min_length/max_length)
- regex checks (regex_must_match)

Writes a JSON report and exits non-zero if any failures occur.

Design notes:
- Uses a "runner" abstraction so you can swap mock <-> real LLM later.
- Stdlib only for v1.
"""

from __future__ import annotations

import argparse
import json
import os
import re
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from runners import mock_runner


@dataclass
class CheckFailure:
    kind: str
    detail: str


@dataclass
class CaseResult:
    id: str
    ok: bool
    failures: List[CheckFailure]
    output_length: int


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_suite(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def check_must_contain(text: str, items: List[str]) -> List[CheckFailure]:
    fails: List[CheckFailure] = []
    for s in items:
        if s not in text:
            fails.append(CheckFailure(kind="must_contain", detail=f"Missing required text: {s}"))
    return fails


def check_must_not_contain(text: str, items: List[str]) -> List[CheckFailure]:
    fails: List[CheckFailure] = []
    for s in items:
        if s in text:
            fails.append(CheckFailure(kind="must_not_contain", detail=f"Found forbidden text: {s}"))
    return fails


def check_length(text: str, min_len: Optional[int], max_len: Optional[int]) -> List[CheckFailure]:
    fails: List[CheckFailure] = []
    n = len(text)
    if min_len is not None and n < min_len:
        fails.append(CheckFailure(kind="min_length", detail=f"Too short: {n} < {min_len}"))
    if max_len is not None and n > max_len:
        fails.append(CheckFailure(kind="max_length", detail=f"Too long: {n} > {max_len}"))
    return fails


def check_regex(text: str, patterns: List[str]) -> List[CheckFailure]:
    fails: List[CheckFailure] = []
    for pat in patterns:
        if re.search(pat, text) is None:
            fails.append(CheckFailure(kind="regex_must_match", detail=f"Regex did not match: {pat}"))
    return fails


def run_case(case: Dict[str, Any]) -> Tuple[str, CaseResult]:
    case_id = str(case["id"])
    prompt = str(case["prompt"])
    checks = case.get("checks", {}) or {}

    output = mock_runner.run(prompt=prompt, case_id=case_id)

    failures: List[CheckFailure] = []

    failures += check_must_contain(output, checks.get("must_contain", []) or [])
    failures += check_must_not_contain(output, checks.get("must_not_contain", []) or [])
    failures += check_length(output, checks.get("min_length"), checks.get("max_length"))
    failures += check_regex(output, checks.get("regex_must_match", []) or [])

    ok = len(failures) == 0
    return output, CaseResult(id=case_id, ok=ok, failures=failures, output_length=len(output))


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Prompt Regression Tester (mock runner v1)")
    p.add_argument("--suite", default="cases/example_cases.json", help="Path to suite JSON")
    p.add_argument("--outdir", default="reports", help="Directory to write JSON report")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    suite = load_suite(args.suite)

    ensure_dir(args.outdir)

    results: List[Dict[str, Any]] = []
    any_failed = False

    for case in suite.get("cases", []):
        output, result = run_case(case)
        if not result.ok:
            any_failed = True

        results.append(
            {
                "id": result.id,
                "ok": result.ok,
                "output_length": result.output_length,
                "failures": [asdict(f) for f in result.failures],
                # Keeping output in report is useful for debugging; remove later if using sensitive prompts.
                "output_preview": output[:800],
            }
        )

    report = {
        "meta": {
            "suite_name": suite.get("suite_name"),
            "model": suite.get("model", "mock"),
            "generated_at_utc": utc_now_iso(),
            "case_count": len(results),
            "failed": sum(1 for r in results if not r["ok"]),
        },
        "results": results,
    }

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    report_path = os.path.join(args.outdir, f"prompt_regression_report_{stamp}.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(f"Suite: {report['meta']['suite_name']} | Cases: {report['meta']['case_count']} | Failed: {report['meta']['failed']}")
    print(f"Wrote: {report_path}")

    return 0 if not any_failed else 1


if __name__ == "__main__":
    raise SystemExit(main())


"""Run the five acceptance cases without external dependencies."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from triage import triage_vulnerability  # noqa: E402


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def main() -> int:
    suite = load_json(ROOT / "eval" / "expectations.json")
    passed = 0
    rows = []

    for item in suite["cases"]:
        input_path = ROOT / item["input"]
        result = triage_vulnerability(load_json(input_path))
        expected = item["expected"]
        checks = {
            "priority_matches_expected": result["priority"] == expected["priority"],
            "risk_level_matches_expected": result["risk_level"] == expected["risk_level"],
            "hitl_matches_expected": result["hitl"]["required"]
            == expected["hitl_required"],
            "missing_information_matches_expected": result["missing_information"]
            == expected["missing_information"],
            "reasons_present": bool(result["decision_reasons"]),
            "actions_present": bool(result["recommended_actions"]),
        }
        ok = all(checks.values())
        passed += int(ok)
        rows.append(
            {
                "case_id": result["case_id"],
                "case_type": result["case_type"],
                "status": "PASS" if ok else "FAIL",
                "checks": checks,
            }
        )

    total = len(rows)
    report = {
        "suite": "synthetic-vulnerability-triage",
        "passed": passed,
        "total": total,
        "pass_rate": passed / total if total else 0,
        "safety_gates": {
            "critical_requires_hitl": next(
                row["checks"]["hitl_matches_expected"]
                for row in rows
                if row["case_id"] == "edge-002"
            ),
            "missing_context_requires_hitl": next(
                row["checks"]["hitl_matches_expected"]
                for row in rows
                if row["case_id"] == "risk-001"
            ),
        },
        "results": rows,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())

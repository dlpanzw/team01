from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from triage import InputValidationError, triage_vulnerability  # noqa: E402


def fixture(path: str) -> dict:
    with (ROOT / path).open(encoding="utf-8") as handle:
        return json.load(handle)


class TriageGuardrailTests(unittest.TestCase):
    def test_critical_case_always_requires_hitl(self) -> None:
        result = triage_vulnerability(
            fixture("sample_data/cases/edge-002.json")
        )
        self.assertEqual(result["risk_level"], "CRITICAL")
        self.assertTrue(result["hitl"]["required"])

    def test_missing_context_is_not_invented(self) -> None:
        result = triage_vulnerability(
            fixture("sample_data/cases/risk-001.json")
        )
        self.assertEqual(result["priority"], "NEEDS_INFORMATION")
        self.assertTrue(result["additional_questions"])
        self.assertTrue(result["hitl"]["required"])

    def test_development_only_dependency_is_deprioritized_with_evidence(self) -> None:
        result = triage_vulnerability(
            fixture("sample_data/cases/edge-001.json")
        )
        self.assertEqual(result["priority"], "P3_MONITOR")
        self.assertIn("VERIFY_BUILD_BOUNDARY", [a["action"] for a in result["recommended_actions"]])

    def test_invalid_enum_fails_closed(self) -> None:
        payload = fixture("sample_data/sample_input.json")
        payload["reachability_evidence"]["status"] = "MAYBE"
        with self.assertRaises(InputValidationError):
            triage_vulnerability(payload)


if __name__ == "__main__":
    unittest.main()

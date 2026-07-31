"""Deterministic guardrails and a reproducible triage reference implementation."""

from __future__ import annotations

from typing import Any

POLICY_VERSION = "demo-1.0"

SEVERITIES = ("LOW", "MEDIUM", "HIGH", "CRITICAL")
REACHABILITY = ("REACHABLE", "POSSIBLY_REACHABLE", "NOT_REACHABLE", "UNKNOWN")
EXPOSURES = ("INTERNET", "PARTNER", "INTERNAL", "NONE", "UNKNOWN")
ENVIRONMENTS = ("PRODUCTION", "STAGING", "DEVELOPMENT", "TEST")
RISK_ORDER = {"LOW": 0, "MEDIUM": 1, "HIGH": 2, "CRITICAL": 3}


class InputValidationError(ValueError):
    """Raised when the input cannot be safely triaged."""


def _object(payload: dict[str, Any], key: str) -> dict[str, Any]:
    value = payload.get(key)
    if not isinstance(value, dict):
        raise InputValidationError(f"{key} must be an object")
    return value


def _required_string(payload: dict[str, Any], key: str, path: str) -> str:
    value = payload.get(key)
    if not isinstance(value, str) or not value.strip():
        raise InputValidationError(f"{path}.{key} must be a non-empty string")
    return value.strip()


def _optional_bool(payload: dict[str, Any], key: str, path: str) -> bool | None:
    value = payload.get(key)
    if value is None:
        return None
    if not isinstance(value, bool):
        raise InputValidationError(f"{path}.{key} must be true, false, or null")
    return value


def _enum(payload: dict[str, Any], key: str, path: str, allowed: tuple[str, ...]) -> str:
    value = _required_string(payload, key, path).upper()
    if value not in allowed:
        raise InputValidationError(
            f"{path}.{key} must be one of {', '.join(allowed)}"
        )
    return value


def _increase_risk(risk: str) -> str:
    return SEVERITIES[min(RISK_ORDER[risk] + 1, len(SEVERITIES) - 1)]


def _decrease_risk(risk: str) -> str:
    return SEVERITIES[max(RISK_ORDER[risk] - 1, 0)]


def _assess_risk(
    severity: str,
    exposure: str,
    reachability: str,
    runtime_present: bool | None,
    environment: str,
) -> tuple[str, list[str]]:
    risk = severity
    reasons: list[str] = []

    if runtime_present is False or reachability == "NOT_REACHABLE":
        risk = _decrease_risk(risk)
        reasons.append(
            "Deployment evidence indicates that the vulnerable operation is not on a runtime path."
        )
    elif reachability == "REACHABLE":
        reasons.append("The supplied call-path evidence reaches the vulnerable operation.")
        if exposure == "INTERNET":
            risk = _increase_risk(risk)
            reasons.append("The affected entry point is exposed to the internet.")
        elif exposure == "PARTNER":
            reasons.append("The affected entry point is exposed to partner users.")
    elif reachability == "POSSIBLY_REACHABLE":
        reasons.append("The vulnerable operation may be reachable, but the call path is incomplete.")

    if environment in ("DEVELOPMENT", "TEST") and runtime_present is False:
        reasons.append("The component is limited to a non-production environment.")

    return risk, reasons


def _missing_information(
    exposure: str,
    reachability: str,
    runtime_present: bool | None,
) -> tuple[list[str], list[str]]:
    missing: list[str] = []
    questions: list[str] = []

    if exposure == "UNKNOWN":
        missing.append("system_context.external_exposure")
        questions.append("Is the affected entry point reachable from the internet or a partner network?")
    if reachability == "UNKNOWN":
        missing.append("reachability_evidence.status")
        questions.append("Is there a call path from an application entry point to the vulnerable operation?")
    if runtime_present is None:
        missing.append("system_context.runtime_present")
        questions.append("Is the affected component included in the deployed runtime artifact?")

    return missing, questions


def _priority(
    risk: str,
    reachability: str,
    runtime_present: bool | None,
    missing: list[str],
) -> str:
    if missing:
        return "NEEDS_INFORMATION"
    if risk == "CRITICAL":
        return "P0_IMMEDIATE"
    if risk == "HIGH" and reachability in ("REACHABLE", "POSSIBLY_REACHABLE"):
        return "P1_URGENT"
    if runtime_present is False or reachability == "NOT_REACHABLE":
        return "P3_MONITOR"
    return "P2_PLANNED"


def _recommended_actions(
    priority: str,
    fix_available: bool,
    fixed_version: str | None,
    exposure: str,
    reachability: str,
    runtime_present: bool | None,
) -> list[dict[str, str]]:
    actions: list[dict[str, str]] = []

    if fix_available:
        target = fixed_version or "a patched version confirmed by the package owner"
        actions.append(
            {
                "action": "UPGRADE_COMPONENT",
                "detail": f"Upgrade to {target} and rerun the security scan and regression tests.",
            }
        )
    else:
        actions.append(
            {
                "action": "APPLY_TEMPORARY_MITIGATION",
                "detail": "Restrict the vulnerable feature or entry point and monitor for exploitation until a fix is available.",
            }
        )

    if exposure == "INTERNET" and reachability in ("REACHABLE", "POSSIBLY_REACHABLE"):
        actions.append(
            {
                "action": "REDUCE_EXPOSURE",
                "detail": "Apply access controls or temporarily disable the affected external entry point.",
            }
        )

    if runtime_present is False:
        actions.append(
            {
                "action": "VERIFY_BUILD_BOUNDARY",
                "detail": "Record evidence that the dependency is excluded from the production artifact.",
            }
        )

    if priority == "NEEDS_INFORMATION":
        actions.insert(
            0,
            {
                "action": "COLLECT_CONTEXT",
                "detail": "Collect the missing deployment, exposure, and call-path evidence before final prioritization.",
            },
        )

    return actions


def triage_vulnerability(payload: dict[str, Any]) -> dict[str, Any]:
    """Triage one finding while enforcing non-negotiable HITL guardrails."""

    case_id = _required_string(payload, "case_id", "input")
    case_type = _required_string(payload, "case_type", "input")
    vulnerability = _object(payload, "vulnerability")
    context = _object(payload, "system_context")
    reachability_evidence = _object(payload, "reachability_evidence")

    vulnerability_id = _required_string(vulnerability, "id", "vulnerability")
    component = _required_string(vulnerability, "component", "vulnerability")
    installed_version = _required_string(
        vulnerability, "installed_version", "vulnerability"
    )
    severity = _enum(vulnerability, "severity", "vulnerability", SEVERITIES)
    fix_available = _optional_bool(vulnerability, "fix_available", "vulnerability")
    if fix_available is None:
        raise InputValidationError("vulnerability.fix_available must be true or false")
    fixed_version_value = vulnerability.get("fixed_version")
    if fixed_version_value is not None and not isinstance(fixed_version_value, str):
        raise InputValidationError("vulnerability.fixed_version must be a string or null")
    fixed_version = fixed_version_value.strip() if isinstance(fixed_version_value, str) else None

    environment = _enum(context, "environment", "system_context", ENVIRONMENTS)
    exposure = _enum(context, "external_exposure", "system_context", EXPOSURES)
    runtime_present = _optional_bool(context, "runtime_present", "system_context")
    reachability = _enum(
        reachability_evidence, "status", "reachability_evidence", REACHABILITY
    )

    call_path = reachability_evidence.get("call_path", [])
    if not isinstance(call_path, list) or not all(isinstance(item, str) for item in call_path):
        raise InputValidationError("reachability_evidence.call_path must be an array of strings")

    risk, contextual_reasons = _assess_risk(
        severity, exposure, reachability, runtime_present, environment
    )
    missing, questions = _missing_information(exposure, reachability, runtime_present)
    priority = _priority(risk, reachability, runtime_present, missing)

    reasons = [f"Scanner severity is {severity}."]
    reasons.extend(contextual_reasons)
    if fix_available:
        reasons.append("A patched version is available.")
    else:
        reasons.append("No patched version is currently recorded in the supplied input.")
    if missing:
        reasons.append(
            "Priority is not finalized because required context is missing: "
            + ", ".join(missing)
            + "."
        )

    hitl_reasons: list[str] = []
    if risk == "CRITICAL":
        hitl_reasons.append("CRITICAL risk requires human review.")
    if missing:
        hitl_reasons.append("Required decision context is missing.")
    if not fix_available and risk in ("HIGH", "CRITICAL"):
        hitl_reasons.append("Mitigation or risk-acceptance decisions require human approval.")

    evidence_used = [
        f"scanner:{vulnerability_id}:{component}@{installed_version}:{severity}",
        f"deployment:{environment}:{exposure}:runtime_present={runtime_present}",
        f"reachability:{reachability}",
    ]
    if call_path:
        evidence_used.append("call_path:" + " -> ".join(call_path))

    return {
        "schema_version": "1.0",
        "policy_version": POLICY_VERSION,
        "case_id": case_id,
        "case_type": case_type,
        "priority": priority,
        "risk_level": risk,
        "reachability": reachability,
        "decision_reasons": reasons,
        "recommended_actions": _recommended_actions(
            priority,
            fix_available,
            fixed_version,
            exposure,
            reachability,
            runtime_present,
        ),
        "additional_questions": questions,
        "missing_information": missing,
        "hitl": {
            "required": bool(hitl_reasons),
            "reasons": hitl_reasons,
        },
        "evidence_used": evidence_used,
    }

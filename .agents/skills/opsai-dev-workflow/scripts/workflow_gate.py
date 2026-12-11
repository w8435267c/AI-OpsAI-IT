"""Pure in-memory workflow gate; never executes commands or reads files."""
from __future__ import annotations

import argparse
import json
from typing import Any

SCHEMA_VERSION = "opsai.workflow/v1"
VERIFICATION_STATUSES = {"PASS", "FAIL", "BLOCKED", "NOT_TESTED", "NOT_APPLICABLE", "UNKNOWN", "FEATURE_DISABLED"}
CAPABILITIES = {
    "S01": {"name": "opsai-project-doctor", "enabled": True, "scope": "supervised read-only health check"},
    "S02": {"name": "opsai-task-planner", "enabled": True, "scope": "supervised read-only planning"},
    "S03": {"name": "opsai-django-development", "enabled": True, "scope": "backend guidance"},
    "S04": {"name": "opsai-frontend-development", "enabled": True, "scope": "frontend guidance"},
    "S05": {"name": "opsai-regression-test", "enabled": True, "scope": "planning/static checks; real pytest disabled"},
    "S06": {"name": "opsai-e2e-test", "enabled": True, "scope": "planning only; real browser disabled"},
    "S07": {"name": "opsai-security-audit", "enabled": True, "scope": "security planning"},
    "S08": {"name": "opsai-postgresql-test", "enabled": True, "scope": "database planning; real DB disabled"},
    "S09": {"name": "opsai-docker-operations", "enabled": True, "scope": "guidance L0 only"},
    "S10": {"name": "opsai-agent-handoff", "enabled": True, "scope": "handoff guidance"},
    "S11": {"name": "opsai-release-acceptance", "enabled": True, "scope": "acceptance guidance"},
}
ROUTES = {
    "requirements": ["S01", "S02"], "planning": ["S01", "S02"],
    "backend": ["S01", "S02", "S03"], "frontend": ["S01", "S02", "S04"],
    "fullstack": ["S01", "S02", "S03", "S04"], "troubleshooting": ["S01", "S09"],
    "database": ["S03", "S08", "S09"], "release": ["S09", "S11"],
    "handoff": ["S10", "S01", "S02"],
}


def _base(task_type: str, task_id: str) -> dict[str, Any]:
    return {"schema_version": SCHEMA_VERSION, "workflow_id": "opsai-dev-workflow", "task_id": task_id,
            "task_type": task_type, "project_identity": {"verified": False}, "current_stage": "W01",
            "task_status": "PLANNING", "required_skills": [], "available_capabilities": list(CAPABILITIES),
            "disabled_capabilities": [], "authorization_status": "AUTHORIZATION_REQUIRED",
            "verification_status": "NOT_TESTED", "blocking_issues": [], "warnings": [],
            "evidence_provenance": {"kind": "SYNTHETIC", "verified": False}, "decision_requests": [],
            "next_actions": [], "delivery_status": "DELIVERY_UNVERIFIED"}


def _invalid(result: dict[str, Any], message: str) -> dict[str, Any]:
    result["task_status"] = "BLOCKED"
    result["verification_status"] = "UNKNOWN"
    result["blocking_issues"].append("INVALID_INPUT: " + message)
    return result


def evaluate(task_type: str, *, task_id: str = "SYNTHETIC-TASK", project_verified: bool = False,
             authorization: str = "AUTHORIZATION_REQUIRED", verification: str = "NOT_TESTED",
             disabled_skills: list[str] | None = None, current_task_conflict: bool = False,
             evidence_stale: bool = False, mode: str = "plan") -> dict[str, Any]:
    result = _base(task_type, task_id)
    # These arguments are untrusted caller declarations, never proof of identity or approval.
    result["project_identity"]["verified"] = False
    if not isinstance(task_type, str) or not isinstance(task_id, str):
        return _invalid(result, "task_type and task_id must be strings")
    if not isinstance(project_verified, bool):
        return _invalid(result, "project_verified must be a boolean declaration")
    if not isinstance(authorization, str):
        return _invalid(result, "authorization must be a string declaration")
    if not isinstance(verification, str) or verification not in VERIFICATION_STATUSES:
        return _invalid(result, "verification is unknown or has an invalid type")
    if not isinstance(mode, str) or mode not in {"inspect", "plan", "next", "review", "resume", "handoff", "execute"}:
        return _invalid(result, "mode is unknown; no execution mode is accepted")
    if not isinstance(current_task_conflict, bool) or not isinstance(evidence_stale, bool):
        return _invalid(result, "conflict and stale flags must be booleans")
    if disabled_skills is not None and (not isinstance(disabled_skills, list) or not all(isinstance(x, str) for x in disabled_skills)):
        return _invalid(result, "disabled_skills must be a list of Skill IDs")
    if disabled_skills and any(skill not in CAPABILITIES for skill in disabled_skills):
        return _invalid(result, "disabled_skills contains an unknown Skill ID")
    if task_type not in ROUTES:
        return _invalid(result, "unknown task type; no route may be inferred")
    required = ROUTES.get(task_type, [])
    result["required_skills"] = required
    if mode == "execute":
        result["task_status"] = "BLOCKED"
        result["verification_status"] = "FEATURE_DISABLED"
        result["blocking_issues"].append("Automatic execution is permanently disabled")
        result["next_actions"] = ["Use supervised planning and obtain separate authorization for real actions"]
        return result
    result["task_status"] = "WAITING_FOR_USER"
    result["decision_requests"].append("当前 Codex 会话必须重新核验项目身份、HEAD、工作区和任务授权")
    if project_verified:
        result["warnings"].append("project_verified is an untrusted caller declaration and was not accepted")
    if current_task_conflict:
        result["task_status"] = "BLOCKED"
        result["blocking_issues"].append("Current task or task state conflict")
    disabled = set(disabled_skills or [])
    unavailable = [skill for skill in required if skill in disabled or not CAPABILITIES[skill]["enabled"]]
    if unavailable:
        result["task_status"] = "BLOCKED"
        result["disabled_capabilities"] = unavailable
        result["blocking_issues"].append("Required Skill capability is missing or disabled: " + ", ".join(unavailable))
    if evidence_stale:
        result["warnings"].append("Evidence is stale until HEAD, worktree and relevant files are rechecked")
        result["verification_status"] = "UNKNOWN"
    result["authorization_status"] = "AUTHORIZATION_REQUIRED"
    if authorization == "APPROVED_BY_OWNER":
        result["warnings"].append("APPROVED_BY_OWNER is an untrusted caller declaration and was not accepted")
    else:
        result["decision_requests"].append("负责人必须独立确认当前项目、任务、文件/环境和停止条件")
    if not evidence_stale:
        result["verification_status"] = verification
    if evidence_stale or verification in {"FAIL", "BLOCKED", "UNKNOWN", "NOT_TESTED", "FEATURE_DISABLED"}:
        result["task_status"] = "BLOCKED"
        result["blocking_issues"].append("Verification evidence cannot support implementation or release readiness")
    if mode == "resume":
        result["task_status"] = "BLOCKED"
        result["blocking_issues"].append("Resume requires fresh project state and authorization verification")
    result["next_actions"] = ["Recheck project identity, HEAD, worktree and task authorization",
                               "Read only references for the selected route"]
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Pure in-memory OpsAI workflow gate")
    parser.add_argument("--scenario", default="planning")
    parser.add_argument("--mode", default="plan")
    args = parser.parse_args()
    print(json.dumps(evaluate(args.scenario, mode=args.mode), ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

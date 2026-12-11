#!/usr/bin/env python3
"""Read-only OpsAI task inspection and plan validation helper."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    yaml = None

SCHEMA = "1.0"
REQUIRED_DOCTOR = {"schema_version", "project_root", "git_branch", "git_head", "current_task", "overall_status", "checks", "blocking_issues", "warnings", "next_actions"}
REQUIRED_PLAN = {"id", "name", "goal", "scope", "acceptance_criteria", "dependencies", "risks", "authorization_required"}


class DuplicateKeyError(ValueError):
    pass


def load_yaml(path: Path) -> tuple[Any, str | None]:
    if yaml is None:
        return None, "PyYAML unavailable"

    class Loader(yaml.SafeLoader):
        pass

    def mapping(loader, node, deep=False):
        result = {}
        for key_node, value_node in node.value:
            key = loader.construct_object(key_node, deep=deep)
            if key in result:
                raise DuplicateKeyError(f"duplicate YAML key: {key}")
            result[key] = loader.construct_object(value_node, deep=deep)
        return result

    Loader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, mapping)
    try:
        return yaml.load(path.read_text(encoding="utf-8"), Loader=Loader), None
    except Exception as exc:  # noqa: BLE001 - deterministic report boundary
        return None, f"{type(exc).__name__}: {exc}"


def task_nodes(value: Any) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    if isinstance(value, dict):
        if "id" in value and ("status" in value or "name" in value):
            result.append(value)
        for child in value.values():
            result.extend(task_nodes(child))
    elif isinstance(value, list):
        for child in value:
            result.extend(task_nodes(child))
    return result


def dependencies(task: dict[str, Any]) -> list[str]:
    result: list[str] = []
    for key in ("depends_on", "dependencies", "depends", "requires"):
        value = task.get(key, [])
        result.extend([value] if isinstance(value, str) else [str(x) for x in value] if isinstance(value, list) else [])
    return result


def dependency_cycles(nodes: list[dict[str, Any]]) -> list[str]:
    """Return task IDs that participate in a dependency cycle."""
    graph = {str(node.get("id")): dependencies(node) for node in nodes}
    state: dict[str, int] = {}
    stack: list[str] = []
    cycles: set[str] = set()

    def visit(node: str) -> None:
        state[node] = 1
        stack.append(node)
        for dependency in graph.get(node, []):
            if dependency not in graph:
                continue
            if state.get(dependency, 0) == 0:
                visit(dependency)
            elif state.get(dependency) == 1:
                start = stack.index(dependency)
                cycles.update(stack[start:])
        stack.pop()
        state[node] = 2

    for node in graph:
        if state.get(node, 0) == 0:
            visit(node)
    return sorted(cycles)


def git(root: Path, args: list[str]) -> tuple[int, str]:
    try:
        proc = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=8, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 127, type(exc).__name__
    return proc.returncode, (proc.stdout + proc.stderr).strip()


def task_state(root: Path, nodes: list[dict[str, Any]]) -> tuple[str, str, str, list[str]]:
    path = root / "tasks" / "CURRENT_TASK.md"
    if not path.is_file():
        return "UNKNOWN", "UNKNOWN", "UNKNOWN", ["CURRENT_TASK.md missing"]
    text = path.read_text(encoding="utf-8", errors="replace")
    if re.search(r"当前没有(?:已授权的)?(?:业务)?(?:实施)?任务", text):
        return "NO_ACTIVE_TASK", "NO_ACTIVE_TASK", "NOT_AUTHORIZED", []
    match = re.search(r"(?:当前唯一任务为|当前任务|唯一当前任务)\s*[：:]?\s*[`\"]?([A-Za-z0-9_-]+)", text)
    if not match:
        return "UNKNOWN", "UNKNOWN", "UNKNOWN", ["current task state could not be identified"]
    task_id = match.group(1)
    status = "UNKNOWN"
    file_status = "UNKNOWN"
    status_match = re.search(r"状态\s*[：:]\s*[`\"]?([^`\"\r\n]+)", text)
    if status_match:
        file_status = status_match.group(1).strip()
        status = file_status
    matches = [task for task in nodes if str(task.get("id")) == task_id]
    if not matches:
        return task_id, status, "UNKNOWN", [f"current task {task_id} is not present in TASKS.yaml"]
    pool_status = matches[0].get("status")
    if file_status not in {"UNKNOWN", ""} and pool_status is not None and str(pool_status) != file_status:
        return task_id, file_status, "UNKNOWN", [f"current task status conflict: CURRENT_TASK={file_status}; TASKS.yaml={pool_status}"]
    if pool_status is not None:
        status = str(pool_status)
    authorization = "WAITING_FOR_USER" if "WAITING" in status.upper() else "NOT_AUTHORIZED" if status.upper().startswith(("DONE", "BACKLOG", "PAUSED")) else "UNKNOWN"
    return task_id, status, authorization, []


def base_result(root: Path, mode: str) -> dict[str, Any]:
    return {"schema_version": SCHEMA, "project_root": str(root), "git_branch": "UNKNOWN", "git_head": "UNKNOWN", "mode": mode, "current_task": {"id": "UNKNOWN", "status": "UNKNOWN"}, "current_task_status": "UNKNOWN", "doctor_status": "NOT_PROVIDED", "planning_status": "UNKNOWN", "dependency_status": "UNKNOWN", "candidate_tasks": [], "proposed_plan": [], "decision_requests": [], "authorization_required": True, "blocking_issues": [], "warnings": [], "next_actions": []}


def validate_doctor(result: dict[str, Any], root: Path) -> list[str]:
    problems = sorted(REQUIRED_DOCTOR - set(result))
    if problems:
        return [f"S01 JSON missing fields: {', '.join(problems)}"]
    if result.get("schema_version") != SCHEMA:
        problems.append("S01 schema_version is unsupported")
    if not isinstance(result.get("project_root"), str):
        problems.append("S01 project_root must be a string")
    if not isinstance(result.get("git_head"), str):
        problems.append("S01 git_head must be a string")
    if not isinstance(result.get("current_task"), dict):
        problems.append("S01 current_task must be an object")
    if not isinstance(result.get("checks"), list):
        problems.append("S01 checks must be a list")
    if not isinstance(result.get("blocking_issues"), list):
        problems.append("S01 blocking_issues must be a list")
    if not isinstance(result.get("overall_status"), str):
        problems.append("S01 overall_status must be a string")
    if Path(str(result.get("project_root"))).resolve() != root.resolve():
        problems.append("S01 project_root does not match inspected root")
    if result.get("git_head") in {None, "UNKNOWN", ""}:
        problems.append("S01 git_head is unavailable")
    if result.get("overall_status") not in {"PASS", "WARN", "BLOCKED", "FAIL", "UNKNOWN"}:
        problems.append("S01 overall_status is invalid")
    return problems


def validate_plan(plan: Any, task_nodes_in_project: list[dict[str, Any]]) -> list[str]:
    items = plan if isinstance(plan, list) else [plan]
    errors: list[str] = []
    if isinstance(plan, list) and not plan:
        return ["plan must contain at least one task item"]
    ids = [str(x.get("id")) for x in items if isinstance(x, dict)]
    errors.extend(f"duplicate plan id: {x}" for x, count in Counter(ids).items() if count > 1)
    plan_ids = set(ids)
    project_tasks = {str(x.get("id")): x for x in task_nodes_in_project}
    internal_graph = {str(x.get("id")): [] for x in items if isinstance(x, dict) and x.get("id") is not None}
    for item in items:
        if not isinstance(item, dict):
            errors.append("plan item is not an object")
            continue
        errors.extend(f"plan item {item.get('id', '<unknown>')} missing field: {field}" for field in sorted(REQUIRED_PLAN - set(item)))
        if not isinstance(item.get("dependencies"), list):
            errors.append(f"plan item {item.get('id', '<unknown>')} dependencies must be a list")
        else:
            for dependency in item["dependencies"]:
                dependency_id = str(dependency)
                if dependency_id not in plan_ids and dependency_id not in project_tasks:
                    errors.append(f"plan item {item.get('id', '<unknown>')} dependency does not exist: {dependency_id}")
                elif dependency_id == str(item.get("id")):
                    errors.append(f"plan item {item.get('id', '<unknown>')} cannot depend on itself")
                elif dependency_id in internal_graph:
                    internal_graph[str(item.get("id"))].append(dependency_id)
                elif str(project_tasks[dependency_id].get("status", "")).upper().split(" / ")[0] not in {"DONE", "COMPLETED"}:
                    errors.append(f"plan item {item.get('id', '<unknown>')} dependency is not complete: {dependency_id}")
        acceptance = item.get("acceptance_criteria")
        if (
            not isinstance(acceptance, list)
            or not acceptance
            or any(not isinstance(criterion, str) or not criterion.strip() for criterion in acceptance)
        ):
            errors.append(f"plan item {item.get('id', '<unknown>')} acceptance_criteria must contain non-empty criteria")
        if item.get("authorization_required") is not True:
            errors.append(f"plan item {item.get('id', '<unknown>')} must require authorization")
    state: dict[str, int] = {}
    stack: list[str] = []
    def visit(node: str) -> None:
        state[node] = 1
        stack.append(node)
        for dependency in internal_graph.get(node, []):
            if state.get(dependency, 0) == 0:
                visit(dependency)
            elif state.get(dependency) == 1:
                errors.append(f"plan dependency cycle: {' -> '.join(stack[stack.index(dependency):] + [dependency])}")
        stack.pop()
        state[node] = 2
    for node in internal_graph:
        if state.get(node, 0) == 0:
            visit(node)
    return errors


def emit(result: dict[str, Any], code: int, as_json: bool) -> int:
    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"planning_status: {result['planning_status']}")
        print(f"project_root: {result['project_root']}")
        print(f"git_branch: {result['git_branch']}")
        print(f"git_head: {result['git_head']}")
        print(f"current_task: {result['current_task']['id']} ({result['current_task']['status']})")
        print(f"doctor_status: {result['doctor_status']}")
        if result["blocking_issues"]:
            print("blocking_issues: " + "; ".join(result["blocking_issues"]))
    return code


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only OpsAI task planner")
    parser.add_argument("--root", required=True)
    parser.add_argument("--mode", choices=("inspect", "next", "plan", "validate", "handoff"), default="inspect")
    parser.add_argument("--doctor-json")
    parser.add_argument("--plan-json")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    root = Path(args.root).expanduser().resolve()
    result = base_result(root, args.mode)
    if not root.is_dir():
        result["planning_status"] = "BLOCKED"
        result["blocking_issues"] = ["project root does not exist"]
        return emit(result, 2, args.json)
    code, branch = git(root, ["branch", "--show-current"])
    head_code, head = git(root, ["rev-parse", "HEAD"])
    if code != 0 or head_code != 0:
        result["planning_status"] = "BLOCKED"
        result["blocking_issues"] = ["Git metadata unavailable"]
        return emit(result, 2, args.json)
    result["git_branch"], result["git_head"] = branch or "DETACHED", head
    if args.doctor_json:
        try:
            doctor = json.loads(Path(args.doctor_json).read_text(encoding="utf-8-sig"))
        except Exception as exc:  # noqa: BLE001 - input boundary
            result["planning_status"] = "BLOCKED"
            result["blocking_issues"] = [f"S01 JSON could not be read: {type(exc).__name__}"]
            return emit(result, 2, args.json)
        result["doctor_status"] = doctor.get("overall_status", "UNKNOWN") if isinstance(doctor, dict) else "UNKNOWN"
        problems = validate_doctor(doctor, root) if isinstance(doctor, dict) else ["S01 JSON is not an object"]
        if isinstance(doctor, dict) and doctor.get("overall_status") in {"BLOCKED", "FAIL", "UNKNOWN"}:
            problems.append(f"S01 overall_status blocks planning: {doctor.get('overall_status')}")
        if isinstance(doctor, dict) and isinstance(doctor.get("blocking_issues"), list) and doctor.get("blocking_issues"):
            problems.append("S01 blocking issues: " + "; ".join(str(x) for x in doctor["blocking_issues"]))
        if isinstance(doctor, dict) and isinstance(doctor.get("checks"), list):
            failed_checks = [str(check.get("check_id", "<unknown>")) for check in doctor["checks"] if isinstance(check, dict) and check.get("status") in {"BLOCKED", "FAIL", "UNKNOWN"}]
            if failed_checks:
                problems.append("S01 failed checks: " + ", ".join(failed_checks))
        if problems:
            result["planning_status"] = "BLOCKED"
            result["blocking_issues"] = problems
            return emit(result, 2, args.json)
        if doctor.get("git_head") != head:
            result["planning_status"] = "BLOCKED"
            result["blocking_issues"] = ["S01 git_head does not match inspected project HEAD"]
            return emit(result, 2, args.json)
    elif args.mode != "inspect":
        result["planning_status"] = "BLOCKED"
        result["blocking_issues"] = ["S01 JSON is required for this planning mode"]
        return emit(result, 2, args.json)
    task_path = root / "tasks" / "TASKS.yaml"
    tasks, error = load_yaml(task_path) if task_path.is_file() else (None, "TASKS.yaml missing")
    if error:
        result["planning_status"] = "BLOCKED"
        result["blocking_issues"] = [error]
        return emit(result, 2, args.json)
    nodes = task_nodes(tasks)
    ids = [str(x.get("id")) for x in nodes]
    duplicates = sorted(x for x, count in Counter(ids).items() if count > 1)
    known = set(ids)
    missing = sorted({dep for node in nodes for dep in dependencies(node) if dep not in known})
    cycles = dependency_cycles(nodes) if not duplicates else []
    result["dependency_status"] = "BLOCKED" if duplicates or missing or cycles else "PASS"
    if duplicates or missing or cycles:
        result["planning_status"] = "BLOCKED"
        result["blocking_issues"] = [
            f"duplicate task IDs: {duplicates}",
            f"missing dependencies: {missing}",
            f"dependency cycles: {cycles}",
        ]
        return emit(result, 2, args.json)
    task_id, status, authorization, state_errors = task_state(root, nodes)
    result["current_task"] = {"id": task_id, "status": status}
    result["current_task_status"] = status
    result["authorization_required"] = authorization != "AUTHORIZED"
    if state_errors:
        result["planning_status"] = "BLOCKED"
        result["blocking_issues"] = state_errors
        return emit(result, 2, args.json)
    result["planning_status"] = "READY_FOR_PLANNING" if task_id == "NO_ACTIVE_TASK" else "WAITING_FOR_USER" if authorization != "AUTHORIZED" else "PLAN_READY_FOR_REVIEW"
    if task_id == "NO_ACTIVE_TASK":
        result["warnings"].append("No authorized business implementation task is active")
        result["decision_requests"].append("Owner must separately authorize any candidate business task")
    if args.mode in {"next", "handoff"}:
        result["candidate_tasks"] = [{"id": str(x.get("id")), "name": x.get("name", ""), "status": x.get("status")} for x in nodes if str(x.get("status")) in {"BACKLOG", "READY"}]
    if args.mode in {"validate", "plan"}:
        if not args.plan_json:
            result["planning_status"] = "BLOCKED"
            result["blocking_issues"] = ["--plan-json is required for plan/validate modes"]
            return emit(result, 2, args.json)
        try:
            plan = json.loads(Path(args.plan_json).read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001 - input boundary
            result["planning_status"] = "BLOCKED"
            result["blocking_issues"] = [f"plan JSON could not be read: {type(exc).__name__}"]
            return emit(result, 2, args.json)
        errors = validate_plan(plan, nodes)
        if errors:
            result["planning_status"] = "BLOCKED"
            result["blocking_issues"] = errors
            return emit(result, 2, args.json)
        result["proposed_plan"] = plan if isinstance(plan, list) else [plan]
    result["next_actions"] = ["Review the read-only result", "Obtain owner authorization before implementation"]
    return emit(result, 0, args.json)


if __name__ == "__main__":
    raise SystemExit(main())

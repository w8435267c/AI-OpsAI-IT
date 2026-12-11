#!/usr/bin/env python3
"""Read-only OpsAI project doctor; it never mutates the inspected project."""
from __future__ import annotations

import argparse
import importlib.metadata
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
REQUIRED = ["AGENTS.md", "README.md", "docs/PROJECT.md", "docs/PROJECT_STATE.md", "docs/HANDOFF.md", "tasks/TASKS.yaml", "tasks/CURRENT_TASK.md"]
SENSITIVE = re.compile(r"(^|[./\\])\.env$|(^|[./\\]).*(secret|token|password|credential|private.?key).*", re.I)


def item(cid: str, category: str, status: str, summary: str, evidence=None, remediation=""):
    return {"check_id": cid, "category": category, "status": status, "summary": summary, "evidence": evidence or [], "remediation_suggestion": remediation}


def git(root: Path, args: list[str], timeout=8):
    try:
        p = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=timeout, check=False)
        return p.returncode, (p.stdout + p.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 127, type(exc).__name__


def safe_yaml(path: Path):
    if yaml is None:
        return None, "PyYAML unavailable"

    class Loader(yaml.SafeLoader):
        pass

    def mapping(loader, node, deep=False):
        result = {}
        for key_node, value_node in node.value:
            key = loader.construct_object(key_node, deep=deep)
            if key in result:
                raise ValueError(f"duplicate YAML key: {key}")
            result[key] = loader.construct_object(value_node, deep=deep)
        return result

    Loader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, mapping)
    try:
        return yaml.load(path.read_text(encoding="utf-8"), Loader=Loader), None
    except Exception as exc:
        return None, f"{type(exc).__name__}: {exc}"


def task_nodes(value: Any):
    result = []
    if isinstance(value, dict):
        if "id" in value and ("status" in value or "name" in value):
            result.append(value)
        for child in value.values():
            result.extend(task_nodes(child))
    elif isinstance(value, list):
        for child in value:
            result.extend(task_nodes(child))
    return result


def deps(task):
    result = []
    for key in ("depends_on", "dependencies", "depends", "requires"):
        value = task.get(key, [])
        result.extend([value] if isinstance(value, str) else [str(x) for x in value] if isinstance(value, list) else [])
    return result


def main():
    parser = argparse.ArgumentParser(description="Read-only OpsAI project health check")
    parser.add_argument("--root", required=True)
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args()
    root = Path(args.root).expanduser().resolve()
    if not root.is_dir():
        result = {"schema_version": SCHEMA, "project_root": str(root), "overall_status": "FAIL", "checks": [item("A001", "identity", "FAIL", "Project root does not exist")], "blocking_issues": ["invalid project path"], "warnings": [], "next_actions": []}
        print(json.dumps(result, ensure_ascii=False, indent=2) if args.as_json else "FAIL: project root does not exist")
        return 3

    code, git_root_text = git(root, ["rev-parse", "--show-toplevel"])
    if code != 0:
        lower_error = git_root_text.lower()
        if "filenotfounderror" in lower_error:
            summary, status, exit_code = "Git command unavailable", "BLOCKED", 2
        elif "timeoutexpired" in lower_error or "permission denied" in lower_error or "cannot open" in lower_error:
            summary, status, exit_code = "Git metadata could not be accessed", "UNKNOWN", 2
        elif "not a git repository" in lower_error:
            summary, status, exit_code = "Git metadata unavailable; non-Git and inaccessible metadata cannot be distinguished", "BLOCKED", 3
        else:
            summary, status, exit_code = "Git identity check failed; cause is unknown", "UNKNOWN", 2
        result = {"schema_version": SCHEMA, "project_root": str(root), "overall_status": status, "checks": [item("A001", "identity", status, summary, [git_root_text] if git_root_text else [], "Confirm Git metadata visibility and repository root")], "blocking_issues": [summary], "warnings": [], "next_actions": ["Run the check in a context where Git metadata is visible"]}
        print(json.dumps(result, ensure_ascii=False, indent=2) if args.as_json else f"{status}: {summary}")
        return exit_code

    checks, blockers, warnings = [], [], []
    git_root = Path(git_root_text.splitlines()[0]).resolve()
    is_opsai = "opsai" in str(git_root).lower()
    checks.append(item("A001", "identity", "PASS" if is_opsai else "WARN", "Git project identified", [str(git_root)]))
    if not is_opsai:
        blockers.append("repository identity is not clearly OpsAI")
    _, branch = git(root, ["branch", "--show-current"])
    _, head = git(root, ["rev-parse", "HEAD"])
    checks.append(item("A002", "identity", "PASS", "Branch and HEAD identified", [f"branch={branch or 'DETACHED'}", f"head={head}"]))

    _, status = git(root, ["status", "--short"])
    status_lines = [x for x in status.splitlines() if x.strip()]
    checks.append(item("B001", "git", "WARN" if status_lines else "PASS", "Working tree status collected", [f"changed_entries={len(status_lines)}"], "Review existing changes before writing" if status_lines else ""))
    if status_lines:
        warnings.append("working tree contains changes or untracked files")
    _, git_dir_text = git(root, ["rev-parse", "--git-dir"])
    git_dir = Path(git_dir_text).resolve()
    locks = list(git_dir.rglob("*.lock")) if git_dir.is_dir() else []
    operations = [x for x in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge", "rebase-apply") if (git_dir / x).exists()]
    checks.append(item("B002", "git", "FAIL" if locks or operations else "PASS", "Git locks and in-progress operations checked", [*(str(x) for x in locks), *operations], "Resolve Git operation before writing" if locks or operations else ""))
    if locks or operations:
        blockers.append("Git lock or in-progress operation detected")
    _, tracked_text = git(root, ["ls-files"])
    sensitive = [x for x in tracked_text.splitlines() if SENSITIVE.search(x)]
    checks.append(item("B003", "security", "FAIL" if sensitive else "PASS", "Sensitive filename tracking checked", [f"count={len(sensitive)}"], "Review tracked sensitive files" if sensitive else ""))
    if sensitive:
        blockers.append("sensitive-looking files are tracked")

    missing = [x for x in REQUIRED if not (root / x).is_file()]
    checks.append(item("C001", "documents", "WARN" if missing else "PASS", "Project control documents checked", missing or ["all required baseline documents exist"], "Review missing documents" if missing else ""))
    if missing:
        warnings.append("required project documents are missing")
    tasks, task_error = safe_yaml(root / "tasks" / "TASKS.yaml") if (root / "tasks" / "TASKS.yaml").is_file() else (None, "TASKS.yaml missing")
    if task_error:
        checks.append(item("C002", "tasks", "BLOCKED", "TASKS.yaml could not be safely parsed", [task_error], "Repair task metadata under owner authorization"))
        blockers.append("TASKS.yaml cannot be safely parsed")
        nodes = []
    else:
        nodes = task_nodes(tasks)
        ids = [str(x.get("id")) for x in nodes]
        duplicates = sorted(x for x, count in Counter(ids).items() if count > 1)
        by_id = set(ids)
        missing_deps = sorted({dep for task in nodes for dep in deps(task) if dep not in by_id})
        self_deps = sorted({str(task.get("id")) for task in nodes if str(task.get("id")) in deps(task)})
        graph = {str(x.get("id")): deps(x) for x in nodes}
        visiting, visited, cycles = set(), set(), set()
        def visit(node, trail):
            if node in visiting:
                cycles.update(trail[trail.index(node):] if node in trail else [node]); return
            if node in visited: return
            visiting.add(node)
            for dep in graph.get(node, []):
                if dep in graph: visit(dep, trail + [node])
            visiting.remove(node); visited.add(node)
        for node in graph: visit(node, [])
        bad = duplicates or missing_deps or self_deps or cycles
        checks.append(item("C002", "tasks", "FAIL" if bad else "PASS", "TASKS.yaml safely parsed and dependencies checked", [f"tasks={len(nodes)}", f"duplicate_ids={duplicates}", f"missing_dependencies={missing_deps}", f"self_dependencies={self_deps}", f"cycle_nodes={sorted(cycles)}"], "Resolve task metadata anomalies" if bad else ""))
        if bad: blockers.append("task metadata or dependency graph is invalid")
    current_task, current_status = "UNKNOWN", "UNKNOWN"
    authorization_status = "UNKNOWN"
    current_file = root / "tasks" / "CURRENT_TASK.md"
    if current_file.is_file():
        text = current_file.read_text(encoding="utf-8", errors="replace")
        no_active = re.search(r"当前没有(?:已授权的)?(?:业务)?(?:实施)?任务", text)
        match = re.search(r"(?:当前唯一任务为|当前任务|唯一当前任务)\s*[：:]?\s*[`\"]?([A-Za-z0-9_-]+)", text)
        status_match = re.search(r"状态\s*[：:]\s*[`\"]?([^`\"\r\n]+)", text)
        if no_active:
            current_task, current_status, authorization_status = "NO_ACTIVE_TASK", "NO_ACTIVE_TASK", "NOT_AUTHORIZED"
        elif match:
            current_task = match.group(1)
            if status_match: current_status = status_match.group(1).strip()
            authorization_status = "WAITING_FOR_USER" if "WAITING" in current_status.upper() else "UNKNOWN"
        elif status_match:
            current_status = status_match.group(1).strip()
    file_status = current_status
    if current_task not in {"UNKNOWN", "NO_ACTIVE_TASK"}:
        matching_tasks = [task for task in nodes if str(task.get("id")) == current_task]
        if not matching_tasks:
            blockers.append(f"current task {current_task} is not present in TASKS.yaml")
        else:
            pool_status = matching_tasks[0].get("status")
            if file_status not in {"UNKNOWN", ""} and pool_status is not None and str(pool_status) != file_status:
                blockers.append(f"current task status conflict: CURRENT_TASK={file_status}; TASKS.yaml={pool_status}")
            elif pool_status is not None:
                current_status = str(pool_status)
    if current_task not in {"UNKNOWN", "NO_ACTIVE_TASK"} and authorization_status == "UNKNOWN":
        authorization_status = "NOT_AUTHORIZED" if current_status.upper().startswith(("DONE", "BACKLOG", "PAUSED")) else "UNKNOWN"
    checks.append(item("C003", "tasks", "PASS" if current_task != "UNKNOWN" else "BLOCKED", "Current task state identification completed", [f"task={current_task}", f"status={current_status}", f"authorization={authorization_status}"], "Provide one authorized current task" if current_task == "UNKNOWN" else ""))
    if current_task == "UNKNOWN": blockers.append("current task state could not be identified")

    checks.append(item("D001", "runtime", "PASS" if (root / "pyproject.toml").is_file() else "WARN", "Python project metadata checked", ["pyproject.toml=" + str((root / "pyproject.toml").is_file())]))
    versions = []
    for package in ("Django", "pytest", "ruff"):
        try:
            versions.append(f"{package}={importlib.metadata.version(package)}")
        except importlib.metadata.PackageNotFoundError:
            versions.append(f"{package}=NOT_INSTALLED")
    checks.append(item("D002", "runtime", "PASS", "Trusted package metadata checked without importing project code", versions))
    test_settings = root / "config" / "settings" / "test.py"
    base_settings = root / "config" / "settings" / "base.py"
    if test_settings.is_file() and base_settings.is_file():
        test_text = test_settings.read_text(encoding="utf-8", errors="replace")
        base_text = base_settings.read_text(encoding="utf-8", errors="replace")
        dotenv_risk = "load_dotenv" in base_text and ("base" in test_text or "from .base" in test_text or "import *" in test_text)
        checks.append(item("D003", "test_isolation", "WARN" if dotenv_risk else "PASS", "Static Django test .env loading risk checked", [f"base_load_dotenv={dotenv_risk}", f"test_settings={test_settings}"], "Use an explicitly isolated test settings path before claiming secret-free test execution" if dotenv_risk else ""))
        if dotenv_risk:
            warnings.append("Django test settings may load the real .env through base.py")
    for rel in ("config/settings/test.py", "pytest.ini", "tox.ini", "deploy/compose.yaml", "docker-compose.yml", ".env"):
        if (root / rel).exists():
            checks.append(item("D" + str(len(checks)).zfill(3), "configuration", "WARN" if rel == ".env" else "PASS", f"Checked {rel} presence without reading contents", ["exists=true"], "Review secret or isolation handling" if rel == ".env" else ""))
            if rel == ".env": warnings.append(".env exists; contents were not read")
    checks.append(item("H001", "skills", "PASS", "Skill discovery paths recorded", ["system=.codex/skills/.system", "user=.agents/skills", "project=.agents/skills", "tooling=independent environment"]))
    overall = "BLOCKED" if blockers else "WARN" if warnings or any(x["status"] == "WARN" for x in checks) else "PASS"
    result = {"schema_version": SCHEMA, "project_root": str(root), "git_branch": branch or "DETACHED", "git_head": head, "current_task": {"id": current_task, "status": current_status}, "current_task_status": current_status, "business_authorization_status": authorization_status, "overall_status": overall, "checks": checks, "blocking_issues": blockers, "warnings": warnings, "next_actions": ["Review blocking issues before write operations"] if blockers else ["Proceed only with explicit task authorization"]}
    if args.as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"overall_status: {overall}\nproject_root: {root}\ngit_branch: {branch or 'DETACHED'}\ngit_head: {head}\ncurrent_task: {current_task} ({current_status})\nbusiness_authorization_status: {authorization_status}")
        for x in checks: print(f"[{x['status']}] {x['check_id']} {x['summary']}")
        if blockers: print("blocking_issues: " + "; ".join(blockers))
        if warnings: print("warnings: " + "; ".join(warnings))
    return 2 if blockers else 1 if any(x["status"] == "FAIL" for x in checks) else 0


if __name__ == "__main__":
    raise SystemExit(main())

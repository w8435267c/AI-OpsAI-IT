#!/usr/bin/env python3
"""Fail-closed OpsAI regression inventory, planning, and synthetic execution."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import secrets
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

SCHEMA = "1.1"
PROJECT = Path(r"D:\Desktop\OpsAI\AI-OpsAI-IT-fusion-integration-01").resolve()
HISTORICAL = Path(r"D:\Desktop\OpsAI\AI-OpsAI-IT-wagtail-poc").resolve()
AUTHORIZED_HEAD = "396ae9462a3b059bb7a2743abda4f5ca38e4ab6f"
VALIDATION_ROOT = Path(r"D:\Temp\opsai-sk010-r3-validation\runs").resolve()
EXIT = {"PASS": 0, "BLOCKED": 2, "UNKNOWN": 2, "FAIL": 3, "NO_TESTS": 3,
        "TIMEOUT": 4, "COLLECTION_ERROR": 6, "ERROR": 6, "NOT_TESTED": 2}
REQUIRED = ("schema_version", "project_root", "git_head", "mode", "test_scope",
            "environment_status", "authorization_required", "execution_status",
            "executed_commands", "collected_count", "passed_count", "failed_count",
            "skipped_count", "error_count", "blocking_issues", "warnings", "evidence",
            "next_actions")
COUNT_FIELDS = ("collected_count", "passed_count", "failed_count", "skipped_count", "error_count")


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest().upper()


def real(path: Path) -> Path:
    return Path(os.path.realpath(path))


def within(child: Path, parent: Path) -> bool:
    try:
        real(child).relative_to(real(parent))
        return True
    except ValueError:
        return False


def reparse(path: Path) -> bool:
    try:
        stat = path.lstat()
        attrs = getattr(stat, "st_file_attributes", 0)
        return bool(attrs & 0x400) or path.is_symlink()
    except OSError:
        return False


def safe_existing(path: Path, *, allow_file=False) -> bool:
    if not path.exists() or (not allow_file and not path.is_dir()):
        return False
    current = path
    while current != current.parent:
        if reparse(current):
            return False
        current = current.parent
    return real(path) == path.resolve()


def fixed_project(root: Path) -> list[str]:
    issues = []
    if root != PROJECT:
        issues.append("project root is not the fixed formal OpsAI project")
    if not safe_existing(PROJECT):
        issues.append("formal project path is not a trusted non-reparse directory")
    if not (PROJECT / ".git").exists():
        issues.append("formal project Git metadata is unavailable")
    try:
        cp = subprocess.run(["git", "-C", str(PROJECT), "rev-parse", "--show-toplevel"],
                            capture_output=True, text=True, timeout=5, check=False)
        if cp.returncode != 0 or real(Path(cp.stdout.strip())) != PROJECT:
            issues.append("formal project Git worktree identity could not be confirmed")
    except (OSError, subprocess.TimeoutExpired):
        issues.append("Git worktree identity check failed")
    try:
        head = subprocess.run(["git", "-C", str(PROJECT), "rev-parse", "HEAD"],
                              capture_output=True, text=True, timeout=5, check=False).stdout.strip()
        branch = subprocess.run(["git", "-C", str(PROJECT), "branch", "--show-current"],
                                capture_output=True, text=True, timeout=5, check=False).stdout.strip()
        if head != AUTHORIZED_HEAD:
            issues.append("formal project HEAD differs from authorized baseline")
        if branch != "fusion/wagtail-poc":
            issues.append("formal project branch differs from authorized baseline")
    except (OSError, subprocess.TimeoutExpired):
        issues.append("formal project branch/HEAD check failed")
    return issues


def base_result(args, *, status="NOT_TESTED", scope=None, env="UNKNOWN", blocks=None,
                warnings=None, evidence=None, commands=None, next_actions=None, counts=None):
    c = counts or {key: "NOT_OBTAINED" for key in COUNT_FIELDS}
    return {"schema_version": SCHEMA, "project_root": str(args.root), "git_head": "UNKNOWN",
            "mode": args.mode, "test_scope": scope or [], "environment_status": env,
            "authorization_required": args.mode in {"preflight", "execute"},
            "execution_status": status, "executed_commands": commands or [], **c,
            "blocking_issues": blocks or [], "warnings": warnings or [],
            "evidence": evidence or [], "next_actions": next_actions or []}


def parse_root(raw: str) -> Path:
    p = Path(raw).expanduser().resolve()
    if not safe_existing(p):
        raise ValueError("root is missing, not a directory, or crosses a reparse point")
    return p


def trusted_validation_root() -> list[str]:
    if VALIDATION_ROOT.exists() and not safe_existing(VALIDATION_ROOT):
        return ["validation root is a symlink or reparse point"]
    try:
        VALIDATION_ROOT.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        return [f"cannot create validation root: {exc}"]
    return []


def validate_run_path(raw: str | None) -> list[str]:
    """Read-only validation; never creates or resolves away a candidate path."""
    if not raw:
        return []
    candidate = Path(os.path.abspath(os.fspath(raw)))
    root = Path(os.path.abspath(os.fspath(VALIDATION_ROOT)))
    if candidate == root or not within(candidate, root):
        return ["run directory is outside the fixed validation root"]
    if candidate.exists() or candidate.is_symlink() or reparse(candidate):
        return ["run directory already exists or is a reparse point; refusing reuse"]
    parent = candidate.parent
    if not parent.exists() or not safe_existing(parent):
        return ["run directory parent is missing or not trusted"]
    current = candidate
    while current != root and current != current.parent:
        if reparse(current):
            return ["run directory path contains a reparse point"]
        current = current.parent
    return []


def new_run_dir(requested: str | None) -> tuple[Path | None, list[str]]:
    issues = trusted_validation_root()
    if issues:
        return None, issues
    if requested:
        issues = validate_run_path(requested)
        if issues:
            return None, issues
        candidate = Path(os.path.abspath(os.fspath(requested)))
    else:
        candidate = VALIDATION_ROOT / f"run-{time.strftime('%Y%m%d-%H%M%S')}-{secrets.token_hex(6)}"
    if candidate.exists() or reparse(candidate.parent):
        return None, ["run directory collision or reparse parent"]
    candidate.mkdir(parents=False)
    return candidate, []


def safe_write_new(path: Path, content: str) -> None:
    if path.exists() or path.is_symlink() or reparse(path.parent):
        raise FileExistsError(f"refusing to overwrite or follow path: {path}")
    if not within(path, VALIDATION_ROOT):
        raise PermissionError("output is outside fixed validation root")
    path.write_text(content, encoding="utf-8", newline="\n")


def git_head(root: Path) -> str:
    try:
        cp = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"],
                            capture_output=True, text=True, timeout=5, check=False)
        return cp.stdout.strip() if cp.returncode == 0 else "UNKNOWN"
    except (OSError, subprocess.TimeoutExpired):
        return "UNKNOWN"


def inventory(args):
    root = args.root
    patterns = {"A_formal": [], "B_wagtail_poc": [], "C_postgresql": [],
                "D_browser_e2e": [], "E_skill_integration": []}
    excluded = {".venv", "node_modules", ".git", "__pycache__", ".pytest_cache", ".ruff_cache"}
    files = [p for p in root.rglob("*") if p.is_file() and not any(x in excluded for x in p.parts)]
    for path in files:
        rel = path.relative_to(root).as_posix(); low = rel.lower()
        if low.startswith("experiments/wagtail_") and ("test" in path.name.lower() or path.suffix == ".py"):
            patterns["B_wagtail_poc"].append(rel)
        elif "postgres" in low or "pg_" in path.name.lower():
            patterns["C_postgresql"].append(rel)
        elif any(x in low for x in ("playwright", "selenium", "e2e", "browser")):
            patterns["D_browser_e2e"].append(rel)
        elif low.startswith(".agents/skills/"):
            patterns["E_skill_integration"].append(rel)
        elif "/tests/" in f"/{low}" or low.startswith("tests/") or path.name.startswith("test_"):
            patterns["A_formal"].append(rel)
    warnings = []
    base = root / "config/settings/base.py"; test = root / "config/settings/test.py"
    if base.exists() and "load_dotenv" in base.read_text(encoding="utf-8", errors="ignore"):
        warnings.append("base.py contains load_dotenv; real .env loading is possible")
    if test.exists() and "from .base import" in test.read_text(encoding="utf-8", errors="ignore"):
        warnings.append("test.py inherits base.py; isolation is not proven")
    if (root / ".env").exists():
        warnings.append("real .env exists; value was not read")
    config = [x for x in ("pytest.ini", "pyproject.toml", "manage.py", "config/settings/test.py",
                          "config/settings/base.py", "conftest.py", "deploy/compose.yaml") if (root / x).exists()]
    if not any((root / x).exists() for x in ("pytest.ini", "pyproject.toml")):
        warnings.append("no pytest.ini or pyproject.toml found")
    return base_result(args, status="PASS", scope=patterns, env="STATIC_ONLY",
                       evidence=config, warnings=warnings,
                       next_actions=["Review isolation before real-project execution"],
                       counts={key: "NOT_OBTAINED" for key in COUNT_FIELDS})


def normalize_changed(raw: str) -> tuple[str | None, str | None]:
    if not raw or "\x00" in raw or any(ch in raw for ch in (";", "&", "|", "<", ">", "`", "\r", "\n")):
        return None, "unsupported or command-like path"
    if Path(raw).is_absolute() or raw.startswith(("/", "\\")):
        return None, "absolute path is not accepted"
    raw = raw.replace("\\", "/")
    parts = PurePosixPath(raw).parts
    if not parts or any(part in ("", ".", "..") for part in parts) or ":" in parts[0]:
        return None, "path traversal or malformed path"
    return "/".join(parts), None


def change_type(root: Path, rel: str) -> str:
    path = root / Path(*rel.split("/"))
    if path.exists() and safe_existing(path, allow_file=True):
        return "EXISTING"
    try:
        cp = subprocess.run(["git", "-C", str(root), "ls-files", "--deleted", "--", rel],
                            capture_output=True, text=True, timeout=5, check=False)
        if cp.returncode == 0 and cp.stdout.strip():
            return "DELETED"
    except (OSError, subprocess.TimeoutExpired):
        pass
    return "UNKNOWN"


def plan(args):
    scope = {key: [] for key in ("formal", "poc", "postgresql", "browser", "skill", "unknown")}
    blocks = []
    for raw in args.changed_file:
        rel, error = normalize_changed(raw)
        if error:
            scope["unknown"].append({"path": raw, "change_type": "UNKNOWN", "reason": error}); blocks.append(error); continue
        kind = ("formal" if rel.startswith(("apps/", "tests/")) else
                "poc" if rel.startswith("experiments/wagtail_") else
                "skill" if rel.startswith(".agents/skills/") else
                "postgresql" if "postgres" in rel.lower() or "pg_" in Path(rel).name.lower() else
                "browser" if any(x in rel.lower() for x in ("playwright", "selenium", "e2e", "browser")) else "unknown")
        item = {"path": rel, "change_type": change_type(args.root, rel)}
        scope[kind].append(item)
        if item["change_type"] == "UNKNOWN":
            blocks.append(f"cannot confirm changed path: {rel}")
    return base_result(args, status="BLOCKED" if blocks else "PASS", scope=scope,
                       env="NOT_EXECUTED", blocks=sorted(set(blocks)),
                       next_actions=["Confirm unknown paths and authorization before execute"])


def verify_interpreter(raw: str) -> tuple[Path | None, str | None]:
    candidate = Path(raw).expanduser().resolve()
    trusted = {real(PROJECT / ".venv/Scripts/python.exe"),
               real(Path(r"C:\Users\Administrator\.codex\tooling\opsai-skill-tools\.venv\Scripts\python.exe"))}
    if candidate not in trusted:
        return None, "interpreter is not in the fixed trusted interpreter allowlist"
    if not candidate.is_file() or reparse(candidate):
        return None, "trusted interpreter path is missing or reparse-linked"
    try:
        clean_env = {"PATH": os.environ.get("PATH", ""), "SystemRoot": os.environ.get("SystemRoot", ""),
                     "PYTHONNOUSERSITE": "1"}
        cp = subprocess.run([str(candidate), "-I", "-B", "-c",
                             "import sys, pytest; print(sys.executable); print(pytest.__file__); print(pytest.__version__)"],
                            cwd=str(VALIDATION_ROOT), capture_output=True, text=True, timeout=5, check=False,
                            env=clean_env)
        lines = cp.stdout.splitlines()
        allowed_pytest = candidate.parents[1] / "Lib" / "site-packages"
        pytest_source_ok = len(lines) >= 2 and within(Path(lines[1]), allowed_pytest)
        if cp.returncode != 0 or len(lines) < 2 or real(Path(lines[0])) != candidate or not pytest_source_ok:
            return None, "interpreter or pytest verification failed"
    except (OSError, subprocess.TimeoutExpired, IndexError):
        return None, "interpreter verification failed"
    return candidate, None


def preflight(args):
    # Fail closed before interpreter/pytest probing or validation-root creation.
    blocks = []
    if not args.owner_authorized:
        blocks.append("owner authorization declaration not supplied")
    if not args.execute_synthetic:
        blocks.append("synthetic execution was not explicitly selected")
    if blocks:
        return base_result(args, status="BLOCKED", env="NOT_EXECUTED",
                           blocks=sorted(set(blocks)), next_actions=[])
    if args.real_project and Path(os.path.abspath(os.fspath(args.real_project))) != PROJECT:
        blocks.append("real-project override does not match fixed protected project")
    blocks.extend(fixed_project(args.root))
    blocks.extend(validate_run_path(args.synthetic_root))
    if blocks:
        return base_result(args, status="BLOCKED", env="NOT_EXECUTED",
                           blocks=sorted(set(blocks)), next_actions=[])
    return base_result(args, status="BLOCKED" if blocks else "PASS", env="STATIC_ONLY",
                       blocks=sorted(set(blocks)), warnings=["interpreter and pytest were not probed in preflight"],
                       next_actions=[] if blocks else ["Run execute only with explicit synthetic authorization"])


def test_source(outcome: str) -> str:
    fixed = {
        "pass": "def test_fixed_contract():\n    assert True\n",
        "fail": "def test_fixed_contract():\n    assert False, 'synthetic failure'\n",
        "collect-error": "raise RuntimeError('synthetic collection error')\n",
        "timeout": "import time\ndef test_fixed_contract():\n    time.sleep(30)\n",
        "empty": "VALUE = 'synthetic input without test functions'\n",
        "skip": "import pytest\n@pytest.mark.skip(reason='synthetic skip')\ndef test_fixed_contract():\n    assert True\n",
    }
    return fixed[outcome]


def parse_junit(path: Path) -> tuple[dict[str, int], str | None]:
    try:
        root = ET.parse(path).getroot()
    except (OSError, ET.ParseError) as exc:
        return {}, f"JUnit XML unavailable or invalid: {exc}"
    suites = [root] if root.tag == "testsuite" else list(root.findall("testsuite"))
    if not suites:
        return {}, "JUnit XML has no testsuite"
    counts = {key: 0 for key in COUNT_FIELDS}
    for suite in suites:
        cases = list(suite.findall("testcase"))
        counts["collected_count"] += len(cases)
        for case in cases:
            if case.find("failure") is not None:
                counts["failed_count"] += 1
            elif case.find("error") is not None:
                counts["error_count"] += 1
            elif case.find("skipped") is not None:
                counts["skipped_count"] += 1
            else:
                counts["passed_count"] += 1
        # Suite-level errors represent collection/setup errors, not executed testcase errors.
    return counts, None


def execute(args):
    pf = preflight(args)
    if pf["execution_status"] != "PASS":
        return pf
    root_issues = trusted_validation_root()
    if root_issues:
        return base_result(args, status="BLOCKED", env="STATIC_ONLY", blocks=root_issues)
    interpreter, error = verify_interpreter(args.python)
    if error or interpreter is None:
        return base_result(args, status="BLOCKED", env="ISOLATION_CHECKED", blocks=[error or "interpreter unavailable"])
    run, issues = new_run_dir(args.synthetic_root)
    if issues or run is None:
        return base_result(args, status="BLOCKED", env="ISOLATION_CHECKED", blocks=issues)
    try:
        safe_write_new(run / "pytest.ini", "[pytest]\naddopts = -p no:cacheprovider\n")
        safe_write_new(run / "test_synthetic_contract.py", test_source(args.synthetic_outcome))
        junit = run / "junit.xml"
        cmd = [str(interpreter), "-I", "-B", "-m", "pytest", "--noconftest", "-c", str(run / "pytest.ini"),
               "-p", "no:cacheprovider", "--junitxml", str(junit), "-q", str(run / "test_synthetic_contract.py")]
        clean_env = {"PATH": os.environ.get("PATH", ""), "SystemRoot": os.environ.get("SystemRoot", ""),
                     "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1", "PYTHONDONTWRITEBYTECODE": "1",
                     "PYTHONNOUSERSITE": "1"}
        started = time.time()
        try:
            cp = subprocess.run(cmd, cwd=str(run), env=clean_env, capture_output=True, text=True,
                                timeout=args.timeout, check=False)
        except subprocess.TimeoutExpired:
            return base_result(args, status="TIMEOUT", scope=["synthetic"], env="ISOLATION_CHECKED",
                               blocks=["pytest subprocess exceeded timeout; no automatic retry"],
                               commands=[cmd], evidence=[str(run)],
                               next_actions=["Manually inspect possible child processes"])
        elapsed = round(time.time() - started, 3)
        counts, parse_error = parse_junit(junit)
        output = (cp.stdout + cp.stderr)[-4000:]
        if parse_error:
            status = "COLLECTION_ERROR" if cp.returncode == 2 else "ERROR"
            blocks = [parse_error, f"pytest return code: {cp.returncode}"]
            counts = {key: "NOT_OBTAINED" for key in COUNT_FIELDS}
            collection_error_count = 1 if cp.returncode == 2 else "NOT_OBTAINED"
        elif cp.returncode == 2:
            status = "COLLECTION_ERROR"; blocks = ["pytest collection error recorded in JUnit/exit code"]
            counts = {key: 0 for key in COUNT_FIELDS}
            collection_error_count = 1
        elif counts["collected_count"] == 0:
            status = "NO_TESTS"; blocks = ["JUnit reports no collected tests"]
            collection_error_count = 0
        elif cp.returncode == 0 and counts["failed_count"] == 0 and counts["error_count"] == 0:
            status = "PASS"; blocks = []
            collection_error_count = 0
        else:
            status = "FAIL"; blocks = ["JUnit failure/error counts and pytest exit code inspected"]
            collection_error_count = 0
        report = base_result(args, status=status, scope=["synthetic"], env="ISOLATION_CHECKED",
                             blocks=blocks, commands=[{"argv": cmd, "returncode": cp.returncode,
                             "elapsed_seconds": elapsed, "output_tail": output}],
                             evidence=[str(run / "junit.xml"), str(run / "test_synthetic_contract.py")],
                             next_actions=[] if status == "PASS" else ["Do not treat this run as a passing regression"],
                             counts=counts)
        report["collection_error_count"] = collection_error_count
        report["evidence_provenance"] = "actual_junit"
        report["script_sha256"] = digest(Path(__file__).resolve())
        safe_write_new(run / "result.json", json.dumps(report, ensure_ascii=False, indent=2))
        return report
    except (OSError, ValueError, PermissionError) as exc:
        return base_result(args, status="ERROR", env="ISOLATION_CHECKED", blocks=[str(exc)], evidence=[str(run)])


def valid_report(data: object) -> tuple[bool, list[str]]:
    if not isinstance(data, dict):
        return False, ["report root is not an object"]
    missing = [key for key in REQUIRED if key not in data]
    errors = [f"missing fields: {missing}"] if missing else []
    for key in COUNT_FIELDS:
        value = data.get(key)
        if not (isinstance(value, int) and not isinstance(value, bool) and value >= 0) and value not in ("NOT_OBTAINED", "NOT_EXECUTED"):
            errors.append(f"invalid count field: {key}")
    numeric = [data.get(k) for k in COUNT_FIELDS if isinstance(data.get(k), int)]
    if all(isinstance(data.get(k), int) for k in COUNT_FIELDS):
        if data["passed_count"] + data["failed_count"] + data["skipped_count"] + data["error_count"] > data["collected_count"]:
            errors.append("count relationship is contradictory")
    if data.get("execution_status") == "PASS":
        if data.get("evidence_provenance") != "actual_junit" or not data.get("executed_commands"):
            errors.append("PASS lacks actual JUnit provenance and executed command")
    return not errors, errors


def evidence(args):
    if args.result_file:
        return base_result(args, status="FEATURE_DISABLED", env="NOT_EXECUTED",
                           blocks=["external --result-file ingestion is disabled; file was not opened"],
                           next_actions=["Use the current execute-produced JUnit/JSON evidence only"])
    if not args.result_file:
        return base_result(args, status="BLOCKED", env="NOT_EXECUTED", blocks=["result file is required"])
    if args.evidence_dir:
        evidence_path = Path(os.path.abspath(os.fspath(args.evidence_dir)))
        if not within(evidence_path, VALIDATION_ROOT):
            return base_result(args, status="BLOCKED", env="NOT_EXECUTED",
                               blocks=["evidence output path is outside the fixed validation root"])
    path = Path(os.path.abspath(os.fspath(args.result_file)))
    if not within(path, VALIDATION_ROOT) or not path.is_file() or reparse(path):
        return base_result(args, status="BLOCKED", env="NOT_EXECUTED",
                           blocks=["result input path is outside the fixed validation root or unavailable"])
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return base_result(args, status="ERROR", env="EVIDENCE_READ", blocks=[f"invalid result: {exc}"])
    valid, errors = valid_report(data)
    if not valid:
        return base_result(args, status="BLOCKED", env="EVIDENCE_READ", blocks=errors,
                           evidence=[str(path)], next_actions=["Provide actual JUnit evidence"])
    data["evidence_provenance"] = "validated_external_report"
    if data.get("execution_status") == "PASS":
        data["execution_status"] = "BLOCKED"
        data.setdefault("blocking_issues", []).append("external JSON cannot authorize a PASS without current JUnit evidence")
    return data


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, type=parse_root)
    parser.add_argument("--real-project", default=str(PROJECT), help="compatibility input; must equal fixed protected project")
    parser.add_argument("--mode", choices=("inventory", "plan", "preflight", "execute", "evidence"), required=True)
    parser.add_argument("--changed-file", action="append", default=[])
    parser.add_argument("--synthetic-root", help="new run directory under the fixed validation root; existing paths are rejected")
    parser.add_argument("--evidence-dir", help="reserved for compatibility; arbitrary evidence paths are rejected")
    parser.add_argument("--result-file")
    parser.add_argument("--python", default=str(PROJECT / ".venv/Scripts/python.exe"))
    parser.add_argument("--timeout", type=float, default=10)
    parser.add_argument("--synthetic-outcome", choices=("pass", "fail", "collect-error", "timeout", "empty", "skip"), default="pass")
    parser.add_argument("--owner-authorized", action="store_true")
    parser.add_argument("--execute-synthetic", action="store_true")
    args = parser.parse_args()
    if args.evidence_dir:
        args.synthetic_root = args.evidence_dir
    try:
        fn = {"inventory": inventory, "plan": plan, "preflight": preflight,
              "execute": execute, "evidence": evidence}[args.mode]
        data = fn(args)
    except (OSError, ValueError) as exc:
        data = base_result(args, status="ERROR", env="UNKNOWN", blocks=[str(exc)])
    data["git_head"] = git_head(args.root) if args.root == PROJECT else "UNKNOWN"
    print(json.dumps(data, ensure_ascii=False, sort_keys=True))
    return EXIT.get(data.get("execution_status"), 6)


if __name__ == "__main__":
    raise SystemExit(main())

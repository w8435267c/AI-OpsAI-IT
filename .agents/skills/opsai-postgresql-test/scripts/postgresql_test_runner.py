from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

PROJECT = Path(r"D:\Desktop\OpsAI\AI-OpsAI-IT-fusion-integration-01")
SYNTHETIC_ROOT = Path(r"D:\Temp\opsai-sk013-s08-validation\synthetic")
EXIT = {"PLANNING_ONLY": 2, "BLOCKED": 2, "FEATURE_DISABLED": 2, "NOT_TESTED": 2}


def inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def safe_root(raw: str) -> tuple[Path | None, list[str]]:
    candidate = Path(raw)
    if not candidate.is_absolute() or candidate not in (PROJECT, SYNTHETIC_ROOT):
        return None, ["root is not an approved project or synthetic boundary"]
    if not candidate.exists() or not candidate.is_dir():
        return None, ["approved root does not exist or is not a directory"]
    try:
        resolved = candidate.resolve(strict=True)
    except OSError:
        return None, ["approved root cannot be resolved"]
    if resolved != candidate.absolute() or candidate.is_symlink():
        return None, ["root is a link or cannot be trusted"]
    if candidate == PROJECT and not ((candidate / ".git").exists() and (candidate / "manage.py").is_file()):
        return None, ["project identity cannot be verified from Git metadata and manage.py"]
    return candidate, []


def build(mode: str, root: str, status: str, blocks: list[str], next_actions: list[str]) -> dict:
    return {"schema_version": "1.0", "mode": mode, "project_identity": root, "test_scope": "static planning and synthetic contract only", "planning_status": status, "isolation_status": "NOT_EXECUTED", "authorization_required": True, "database_execution_status": "NOT_TESTED" if status != "FEATURE_DISABLED" else "FEATURE_DISABLED", "migration_execution_status": "NOT_TESTED" if status != "FEATURE_DISABLED" else "FEATURE_DISABLED", "evidence_provenance": "internal fixed runner result; no external report accepted", "blocking_issues": blocks, "limitations": ["No project import, database driver, SQL, Docker, migration, network, credential or environment-file access."], "next_actions": next_actions}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["inventory", "plan", "preflight", "migration-review", "evidence", "execute"], required=True)
    parser.add_argument("--root", default=str(SYNTHETIC_ROOT))
    parser.add_argument("--scenario", default="normal")
    args = parser.parse_args()
    root, blocks = safe_root(args.root)
    if blocks:
        data = build(args.mode, args.root, "BLOCKED", blocks, ["provide a trusted fixed boundary"])
    elif args.mode == "execute":
        data = build(args.mode, str(root), "FEATURE_DISABLED", ["database execution is disabled in S08"], ["obtain a separately authorized implementation"])
    elif args.mode == "evidence":
        data = build(args.mode, str(root), "FEATURE_DISABLED", ["external evidence ingestion is disabled"], ["use only internal fixed synthetic definitions"])
    elif args.mode == "preflight" and args.scenario in {"missing-isolation", "unauthorized"}:
        data = build(args.mode, str(root), "BLOCKED", ["required isolation or authorization is missing"], ["stop; do not execute database tests"])
    elif args.mode == "migration-review":
        data = build(args.mode, str(root), "PLANNING_ONLY", ["migration execution is not permitted"], ["review migration and rollback prerequisites manually"])
    else:
        data = build(args.mode, str(root), "PLANNING_ONLY", ["no database execution evidence exists"], ["remain under supervised planning"])
    print(json.dumps(data, ensure_ascii=False, sort_keys=True))
    return EXIT[data["planning_status"]]


if __name__ == "__main__":
    raise SystemExit(main())

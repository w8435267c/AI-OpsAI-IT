from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re

SCHEMA = "1.0"
PROJECT = Path(r"D:\Desktop\OpsAI\AI-OpsAI-IT-fusion-integration-01").resolve()
SYNTHETIC_ROOT = Path(r"D:\Temp\opsai-sk012-s07-validation\synthetic").resolve()
MAX_FILES, MAX_BYTES, MAX_DEPTH = 4000, 1024 * 1024, 8
EXIT = {"COMPLETED": 0, "COMPLETED_WITH_FINDINGS": 0, "PLANNING_ONLY": 2, "FEATURE_DISABLED": 2, "BLOCKED": 2, "UNKNOWN": 2, "ERROR": 6}
SAFE_SUFFIXES = {".py", ".toml", ".yaml", ".yml", ".json", ".md", ".txt", ".ini", ".cfg", ".example"}
SECRET_NAMES = (".env", "secret", "credential", "token", "private", "id_rsa")
EXCLUDED_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__"}


def digest(path: Path) -> str:
    h = hashlib.sha256(); h.update(path.read_bytes()); return h.hexdigest().upper()


def reparse(path: Path) -> bool:
    try: return path.is_symlink() or bool(getattr(path.lstat(), "st_file_attributes", 0) & 0x400)
    except OSError: return True


def inside(path: Path, parent: Path) -> bool:
    try: path.resolve().relative_to(parent.resolve()); return True
    except (ValueError, OSError): return False


def result(args, status, *, scanned=None, skipped=None, findings=None, blocks=None, limitations=None, scope=None):
    return {"schema_version": SCHEMA, "project_root": str(args.root), "git_head": "UNKNOWN", "mode": args.mode,
            "audit_scope": scope or [], "scanned_files": scanned or [], "skipped_files": skipped or [], "findings": findings or [],
            "blocking_issues": blocks or [], "limitations": limitations or [], "audit_status": status,
            "release_security_status": "NOT_APPROVED", "next_actions": ["Human review required; dynamic security evidence is not supplied"]}


def finding(fid, category, path, line, rule, summary, remediation, *, severity="MEDIUM", confidence="LOW", verification="STATIC_SIGNAL"):
    return {"finding_id": fid, "category": category, "severity": severity, "confidence": confidence, "verification_status": verification,
            "file_path": path, "line_number": line, "rule_id": rule, "evidence_summary": summary, "affected_scope": "static source review",
            "remediation_suggestion": remediation, "authorization_required": True}


def safe_root(raw: str):
    p = Path(raw).absolute()
    if p != PROJECT and not inside(p, SYNTHETIC_ROOT): return None, ["root is outside fixed authorized project or synthetic boundary"]
    if not p.is_dir() or reparse(p): return None, ["root is missing or reparse-linked"]
    return p, []


def files_for(root: Path, requested: list[str]):
    scanned, skipped, blocks = [], [], []
    for raw in requested:
        parts = PurePosixPath(raw.replace("\\", "/")).parts
        if "\x00" in raw or Path(raw).is_absolute() or any(part == ".." for part in parts):
            blocks.append("unsupported or out-of-bound requested path: " + raw); continue
        path = root.joinpath(*parts)
        if not inside(path, root) or reparse(path):
            blocks.append("requested path crosses a link or boundary: " + raw); continue
        if not path.is_file():
            blocks.append("requested file cannot be confirmed: " + raw); continue
        rel = path.relative_to(root).as_posix()
        if len(path.relative_to(root).parts) > MAX_DEPTH: skipped.append({"path": rel, "reason": "depth limit"}); continue
        if any(part.lower() in EXCLUDED_DIRS for part in path.relative_to(root).parts):
            skipped.append({"path": rel, "reason": "excluded environment or repository directory"}); continue
        if any(part.lower() in SECRET_NAMES or part.lower().startswith(SECRET_NAMES) for part in path.parts): skipped.append({"path": rel, "reason": "possible secret-bearing path; content not read"}); continue
        if path.suffix.lower() not in SAFE_SUFFIXES: skipped.append({"path": rel, "reason": "unsupported file type"}); continue
        try: size = path.stat().st_size
        except OSError: blocks.append("file metadata unavailable: " + rel); continue
        if size > MAX_BYTES: skipped.append({"path": rel, "reason": "file size limit"}); continue
        skipped.append({"path": rel, "reason": "CONTENT_SCAN_DISABLED; metadata-only scope validation"})
        if len(skipped) > MAX_FILES: blocks.append("file count limit exceeded"); break
    return scanned, skipped, blocks


def scan(args):
    root, blocks = safe_root(str(args.root))
    if blocks: return result(args, "BLOCKED", blocks=blocks)
    if not args.changed_file:
        return result(args, "PLANNING_ONLY", blocks=["no explicit approved file list; content scanning is disabled"], limitations=["scope planning only; no file content read or hash calculated"], scope=["approved file list required"])
    scanned, skipped, blocks = files_for(root, args.changed_file)
    return result(args, "BLOCKED" if blocks else "FEATURE_DISABLED", scanned=[], skipped=skipped, findings=[], blocks=blocks + ["content scanning is disabled; no file content or content hash was read"], limitations=["Planning and metadata-only scope validation; no code execution, dynamic testing, network or dependency installation."], scope=[args.mode])


def diff_review(args):
    if not args.changed_file: return result(args, "UNKNOWN", blocks=["changed-file scope is required"])
    root, blocks = safe_root(str(args.root))
    if blocks: return result(args, "BLOCKED", blocks=blocks)
    scoped = []
    for raw in args.changed_file:
        parts = PurePosixPath(raw.replace("\\", "/")).parts
        if "\x00" in raw or Path(raw).is_absolute() or any(part == ".." for part in parts): blocks.append("unsupported or out-of-bound changed path"); continue
        rel = PurePosixPath(raw.replace("\\", "/")); candidate = root.joinpath(*rel.parts)
        if not inside(candidate, root) or reparse(candidate): blocks.append("changed path crosses a link or boundary"); continue
        if not candidate.is_file(): blocks.append("changed path cannot be confirmed: " + str(rel)); continue
        scoped.append(str(rel))
    return result(args, "BLOCKED" if blocks else "COMPLETED", scanned=scoped, blocks=sorted(set(blocks)), scope=["authorized changed files"])


def main():
    p = argparse.ArgumentParser(); p.add_argument("--mode", choices=("inspect", "diff-review", "permission-check", "configuration-review", "dependency-review", "release-audit"), required=True); p.add_argument("--root", default=str(PROJECT)); p.add_argument("--changed-file", action="append", default=[]); args = p.parse_args(); root, blocks = safe_root(args.root)
    data = result(args, "BLOCKED", blocks=blocks) if blocks else scan(args)
    print(json.dumps(data, ensure_ascii=False, sort_keys=True)); return EXIT.get(data["audit_status"], 6)


if __name__ == "__main__": raise SystemExit(main())

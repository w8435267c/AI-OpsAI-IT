from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

SCHEMA = "1.0"
PROJECT = Path(r"D:\Desktop\OpsAI\AI-OpsAI-IT-fusion-integration-01").resolve()
HISTORICAL = Path(r"D:\Desktop\OpsAI\AI-OpsAI-IT-wagtail-poc").resolve()
SYNTHETIC_ROOT = Path(r"D:\Temp\opsai-sk011-r1-validation\evidence").resolve()
EXIT = {"PASS": 0, "BLOCKED": 2, "UNKNOWN": 2, "NOT_TESTED": 2, "FEATURE_DISABLED": 2, "ERROR": 6}
CASE_FIELDS = ("id", "source", "objective", "prerequisites", "role_category", "steps", "expected", "cleanup", "evidence", "status")


def sha(path: Path) -> str:
    h = hashlib.sha256(); h.update(path.read_bytes()); return h.hexdigest().upper()


def result(args, status, *, scope=None, blocks=None, cases=None, provenance="SYNTHETIC", evidence=None):
    return {"schema_version": SCHEMA, "mode": args.mode, "project_root": str(PROJECT),
            "execution_status": status, "provenance": provenance, "browser_execution": False,
            "test_scope": scope or [], "cases": cases or [], "blocking_issues": blocks or [],
            "evidence": evidence or [], "next_actions": [] if status == "PASS" else ["Obtain explicit isolated-environment authorization before any real execution"]}


def project_assets():
    if not PROJECT.is_dir() or PROJECT.is_symlink():
        return None
    formal = sorted(str(p.relative_to(PROJECT)).replace("\\", "/") for p in PROJECT.glob("**/tests/**") if p.is_file())
    poc = sorted(str(p.relative_to(HISTORICAL)).replace("\\", "/") for p in HISTORICAL.glob("experiments/wagtail_*/**") if p.is_file()) if HISTORICAL.is_dir() else []
    return {"formal_project": formal[:200], "wagtail_poc": poc[:200], "wagtail_poc_available": HISTORICAL.is_dir()}


def inspect(args):
    assets = project_assets()
    if assets is None:
        return result(args, "UNKNOWN", blocks=["formal project identity or path could not be confirmed"])
    return result(args, "PASS", scope=["formal_project", "wagtail_poc"], cases=[assets])


def validate_case(case):
    missing = [key for key in CASE_FIELDS if key not in case]
    if missing: return ["missing case fields: " + ", ".join(missing)]
    if not isinstance(case["id"], str) or not case["id"].startswith("S06-"): return ["invalid case id"]
    if any(x in json.dumps(case, ensure_ascii=False) for x in ("http://", "https://", "playwright", "selenium")): return ["browser or external address is prohibited"]
    return []


def fixed_cases():
    return [{"id": "S06-T%02d" % n, "source": "fixed-matrix", "objective": "synthetic contract check",
             "prerequisites": ["synthetic input only"], "role_category": "UNCONFIRMED",
             "steps": ["validate fixed plan metadata"], "expected": "recorded without browser execution",
             "cleanup": "none", "evidence": ["structured synthetic JSON"], "status": "NOT_TESTED"} for n in range(1, 17)]


def smoke(args):
    cases = fixed_cases(); errors = [e for c in cases for e in validate_case(c)]
    return result(args, "BLOCKED" if errors else "PASS", scope=["synthetic_case_schema"], cases=cases, blocks=errors)


def scenario(args):
    cases = fixed_cases()
    return result(args, "NOT_TESTED", scope=["plan_only"], cases=cases, blocks=["scenario generation is planning only; browser execution is disabled"])


def regression(args):
    return result(args, "NOT_TESTED", scope=["recommendation_only"], cases=fixed_cases(), blocks=["regression mode recommends cases but does not execute them"])


def evidence(args):
    if args.synthetic_report:
        return result(args, "BLOCKED", blocks=["external synthetic-report input is FEATURE_DISABLED; file was not opened"])
    return result(args, "FEATURE_DISABLED", blocks=["external evidence ingestion is disabled; use fixed synthetic cases only"])


def main():
    p = argparse.ArgumentParser(); p.add_argument("--mode", choices=("inspect", "smoke", "scenario", "regression", "evidence"), required=True); p.add_argument("--synthetic-report")
    args = p.parse_args(); fn = {"inspect": inspect, "smoke": smoke, "scenario": scenario, "regression": regression, "evidence": evidence}[args.mode]
    data = fn(args); print(json.dumps(data, ensure_ascii=False, sort_keys=True)); return EXIT[data["execution_status"]]


if __name__ == "__main__": raise SystemExit(main())

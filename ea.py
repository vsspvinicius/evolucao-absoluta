#!/usr/bin/env python3
"""Portable command-line entry point for EVOLUÇÃO ABSOLUTA."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))


def run(args):
    return subprocess.run([sys.executable, *args], cwd=ROOT).returncode


def main():
    parser = argparse.ArgumentParser(prog="ea", description="EVOLUÇÃO ABSOLUTA — portable toolkit")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("version")
    prompt = sub.add_parser("prompt")
    prompt.add_argument("--version", choices=["V11", "V12"], default="V11")
    sub.add_parser("check")
    sub.add_parser("test")
    verify = sub.add_parser("verify")
    verify.add_argument("archive")
    verify.add_argument("--checksum", default=None)
    audit = sub.add_parser("audit-verify")
    audit.add_argument("database")
    pending_audit = sub.add_parser("audit-pending")
    pending_audit.add_argument("database")
    mission = sub.add_parser("mission")
    for flag, default in [
        ("--mission", "architecture/mission.example.json"),
        ("--opportunities", "architecture/opportunity_diagnostic.example.json"),
        ("--inventory", "architecture/capability_map.json"),
        ("--outcomes", "architecture/outcome_records.example.json"),
    ]:
        mission.add_argument(flag, default=default)
    mission.add_argument("--execution-plan", dest="plan", default=None)
    mission.add_argument("--output", default=None)
    args = parser.parse_args()

    if args.command == "version":
        print(f'{MANIFEST["title"]} {MANIFEST["version"]}\nDefault prompt: {MANIFEST["default_prompt"]}\nRuntime: Python standard library; AI model connection is separate.')
        return 0
    if args.command == "prompt":
        path = ROOT / ("prompts/EVOLUCAO_ABSOLUTA_V11.md" if args.version == "V11" else "prompts/EVOLUCAO_ABSOLUTA_V12_MESTRE_CONSOLIDADO_CANDIDATO.md")
        sys.stdout.write(path.read_text(encoding="utf-8"))
        return 0
    if args.command == "test":
        return run(["-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py", "-v"])
    if args.command == "check":
        code = run(["-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py", "-v"])
        return code if code else run(["scripts/validate_repo.py"])
    if args.command == "audit-verify":
        return run(["scripts/execution_audit.py", "verify", args.database])
    if args.command == "audit-pending":
        return run(["scripts/execution_audit.py", "pending", args.database])
    if args.command == "verify":
        command = ["scripts/verify_distribution.py", args.archive]
        if args.checksum:
            command.extend(["--checksum", args.checksum])
        return run(command)

    command = ["-m", "scripts.orchestration_engine", "--mission", args.mission, "--opportunities", args.opportunities, "--inventory", args.inventory, "--outcomes", args.outcomes]
    if args.plan:
        command.extend(["--execution-plan", args.plan])
    if args.output:
        command.extend(["--output", args.output])
    return run(command)


if __name__ == "__main__":
    raise SystemExit(main())

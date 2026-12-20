#!/usr/bin/env python3
"""Portable command-line entry point for EVOLUÇÃO ABSOLUTA."""
import argparse,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
MANIFEST=json.loads((ROOT/"manifest.json").read_text(encoding="utf-8"))
def run(args): return subprocess.run([sys.executable,*args],cwd=ROOT).returncode
def main():
 p=argparse.ArgumentParser(prog="ea",description="EVOLUÇÃO ABSOLUTA — portable toolkit"); sub=p.add_subparsers(dest="command",required=True)
 sub.add_parser("version")
 prompt=sub.add_parser("prompt"); prompt.add_argument("--version",choices=["V11","V12"],default="V11")
 sub.add_parser("check"); sub.add_parser("test")
 mission=sub.add_parser("mission")
 for flag,default in [("--mission","architecture/mission.example.json"),("--opportunities","architecture/opportunity_diagnostic.example.json"),("--inventory","architecture/capability_map.json"),("--outcomes","architecture/outcome_records.example.json")]: mission.add_argument(flag,default=default)
 mission.add_argument("--execution-plan",dest="plan",default=None); mission.add_argument("--output",default=None)
 a=p.parse_args()
 if a.command=="version":
  print(f'{MANIFEST["title"]} {MANIFEST["version"]}\nDefault prompt: {MANIFEST["default_prompt"]}\nRuntime: Python standard library; AI model connection is separate.'); return 0
 if a.command=="prompt":
  path=ROOT/("prompts/EVOLUCAO_ABSOLUTA_V11.md" if a.version=="V11" else "prompts/EVOLUCAO_ABSOLUTA_V12_MESTRE_CONSOLIDADO_CANDIDATO.md")
  sys.stdout.write(path.read_text(encoding="utf-8")); return 0
 if a.command=="test": return run(["-m","unittest","discover","-s","tests","-p","test_*.py","-v"])
 if a.command=="check":
  code=run(["-m","unittest","discover","-s","tests","-p","test_*.py","-v"])
  return code if code else run(["scripts/validate_repo.py"])
 cmd=["-m","scripts.orchestration_engine","--mission",a.mission,"--opportunities",a.opportunities,"--inventory",a.inventory,"--outcomes",a.outcomes]
 if a.plan: cmd.extend(["--execution-plan",a.plan])
 if a.output: cmd.extend(["--output",a.output])
 return run(cmd)
if __name__=="__main__": raise SystemExit(main())

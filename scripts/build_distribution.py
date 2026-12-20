#!/usr/bin/env python3
"""Build a clean portable ZIP without local secrets or runtime data."""
import argparse,json,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
EXCLUDED_PARTS={".git","__pycache__",".pytest_cache",".venv","venv","dist","build",".idea",".vscode"}
EXCLUDED_NAMES={".env",".env.local",".env.production","credentials.json"}
EXCLUDED_SUFFIXES={".pyc",".pyo",".pem",".key"}
EXCLUDED_TOP_LEVEL={"blind","private","secrets","evidence","checkpoints","credentials"}
def included(path):
 rel=path.relative_to(ROOT)
 return not (any(x in EXCLUDED_PARTS for x in rel.parts) or any(part.lower() in EXCLUDED_TOP_LEVEL for part in rel.parts) or (path.name in EXCLUDED_NAMES or path.name.startswith(".env.")) or path.suffix.lower() in EXCLUDED_SUFFIXES or path.name.endswith((".tmp",".secret",".token"))) and path.is_file()
def build(output):
 manifest=json.loads((ROOT/"manifest.json").read_text(encoding="utf-8")); version=manifest["version"]; output=Path(output)
 if not output.is_absolute(): output=ROOT/output
 output.parent.mkdir(parents=True,exist_ok=True); archive_root=f"evolucao-absoluta-{version}"
 files=sorted(p for p in ROOT.rglob("*") if included(p) and p!=output)
 with zipfile.ZipFile(output,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for path in files: z.write(path,f"{archive_root}/{path.relative_to(ROOT).as_posix()}")
 with zipfile.ZipFile(output,"r") as z:
  bad=z.testzip(); names=z.namelist()
  if bad: raise RuntimeError(f"ZIP corrompido: {bad}")
  if not any(n.endswith("/ea.py") for n in names): raise RuntimeError("Distribuição sem ea.py.")
  if any("/.env" in n or n.endswith((".pem",".key")) for n in names): raise RuntimeError("Possível segredo incluído.")
 return {"version":version,"output":str(output),"files":len(files),"bytes":output.stat().st_size}
def main():
 p=argparse.ArgumentParser(description=__doc__); p.add_argument("--output",default="dist/evolucao-absoluta.zip"); print(json.dumps(build(p.parse_args().output),ensure_ascii=False,indent=2))
if __name__=="__main__": main()

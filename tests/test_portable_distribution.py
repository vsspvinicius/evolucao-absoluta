import importlib.util,json,subprocess,sys,tempfile,unittest,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location("build_distribution",ROOT/"scripts/build_distribution.py")
MOD=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(MOD)
class PortableDistributionTests(unittest.TestCase):
 def test_launcher_reports_manifest_version(self):
  result=subprocess.run([sys.executable,str(ROOT/"ea.py"),"version"],cwd=ROOT,capture_output=True,text=True)
  self.assertEqual(result.returncode,0,result.stderr)
  manifest=json.loads((ROOT/"manifest.json").read_text(encoding="utf-8"))
  self.assertIn(manifest["version"],result.stdout)
 def test_private_paths_and_credentials_are_excluded(self):
  for name in ("blind/private-key.json","nested/secrets/token.txt","evidence/run.json","config/.env.production","certs/signing.pem","api.key"):
   self.assertFalse(MOD.included(ROOT/name),name)
 def test_launcher_is_included(self):
  self.assertTrue(MOD.included(ROOT/"ea.py"))
 def test_mission_cli_runs_with_bundled_examples(self):
  result=subprocess.run([sys.executable,str(ROOT/"ea.py"),"mission"],cwd=ROOT,capture_output=True,text=True)
  self.assertEqual(result.returncode,0,result.stderr)
  self.assertIn("READY_FOR_HUMAN_REVIEW",result.stdout)
 def test_zip_build_is_readable_and_has_expected_files(self):
  with tempfile.TemporaryDirectory() as tmp:
   target=Path(tmp)/"portable.zip"; result=MOD.build(target)
   self.assertGreater(result["files"],0)
   with zipfile.ZipFile(target) as archive:
    self.assertIsNone(archive.testzip())
    names=archive.namelist()
    self.assertTrue(any(n.endswith("/ea.py") for n in names))
    self.assertTrue(any(n.endswith("/docs/INSTALLATION.md") for n in names))
    self.assertFalse(any("/.env" in n or n.endswith((".pem",".key")) for n in names))
if __name__=="__main__": unittest.main()

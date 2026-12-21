"""Tests for archive digest and ZIP safety verification."""
import hashlib, importlib.util, io, tempfile, unittest, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("archives", ROOT / "scripts/verify_artifact_archives.py")
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)

class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.good = Path(self.tmp.name) / "good.zip"
        with zipfile.ZipFile(self.good, "w", zipfile.ZIP_DEFLATED) as z: z.writestr("docs/readme.txt", "safe")
    def tearDown(self): self.tmp.cleanup()
    def test_valid_zip(self):
        self.assertEqual(mod.inspect_zip(self.good), (1, 4))
    def test_rejects_traversal(self):
        p = Path(self.tmp.name) / "bad.zip"
        with zipfile.ZipFile(p, "w") as z: z.writestr("../escape", "x")
        with self.assertRaises(mod.VerificationError): mod.inspect_zip(p)
    def test_rejects_absolute_path(self):
        p = Path(self.tmp.name) / "abs.zip"
        with zipfile.ZipFile(p, "w") as z: z.writestr("/rooted", "x")
        with self.assertRaises(mod.VerificationError): mod.inspect_zip(p)
    def test_rejects_dot_and_empty_path_segments(self):
        for entry in ("docs/./readme.txt", "docs//readme.txt"):
            p = Path(self.tmp.name) / ("bad-" + str(len(entry)) + ".zip")
            with zipfile.ZipFile(p, "w") as z: z.writestr(entry, "x")
            with self.assertRaises(mod.VerificationError): mod.inspect_zip(p)
    def test_rejects_duplicate_entries(self):
        p = Path(self.tmp.name) / "duplicate.zip"
        with zipfile.ZipFile(p, "w") as z:
            z.writestr("same.txt", "first")
            z.writestr("same.txt", "second")
        with self.assertRaises(mod.VerificationError): mod.inspect_zip(p)
    def test_rejects_malformed_zip(self):
        p = Path(self.tmp.name) / "bad.zip"; p.write_bytes(b"not zip")
        with self.assertRaises(mod.VerificationError): mod.inspect_zip(p)
    def test_rejects_digest_mismatch(self):
        with self.assertRaises(mod.VerificationError):
            mod.download_and_verify(10, "sha256:bad", Path(self.tmp.name) / "out.zip")
    def test_rejects_malformed_content_length_and_cleans_partial_file(self):
        class Response:
            headers = {"Content-Length": "not-a-number"}
            def __enter__(self): return self
            def __exit__(self, *args): return False
        class Opener:
            def open(self, request, timeout): return Response()
        original = mod.urllib.request.build_opener
        mod.urllib.request.build_opener = lambda *args: Opener()
        target = Path(self.tmp.name) / "partial.zip"
        try:
            with self.assertRaises(mod.VerificationError):
                mod.download_and_verify(10, "sha256:" + "0" * 64, target)
            self.assertFalse(target.exists())
        finally:
            mod.urllib.request.build_opener = original

    def test_existing_destination_is_preserved(self):
        target = Path(self.tmp.name) / "existing.zip"
        target.write_bytes(b"keep this file")
        with self.assertRaises(FileExistsError):
            mod.download_and_verify(10, "sha256:" + "0" * 64, target)
        self.assertEqual(target.read_bytes(), b"keep this file")
    def test_redirect_removes_credentials(self):
        from urllib.request import Request
        request = Request("https://api.github.com/x", headers={"Authorization":"Bearer secret","Cookie":"session=secret"})
        redirected = mod.SafeRedirect().redirect_request(request, None, 302, "Found", {}, "https://objects.githubusercontent.com/file")
        self.assertNotIn("Authorization", redirected.headers)
        self.assertNotIn("Cookie", redirected.headers)

    def test_rejects_redirect_host(self):
        from urllib.request import Request
        with self.assertRaises(mod.VerificationError):
            mod.SafeRedirect().redirect_request(Request("https://api.github.com/x"), None, 302, "Found", {}, "https://evil.example/x")
    def test_rejects_invalid_commit_sha_before_download(self):
        b={"repository":mod.REPOSITORY,"run":{"id":2,"head_sha":"bad","status":"completed","conclusion":"success"},
           "artifacts":[{} for _ in range(6)]}
        with self.assertRaises(mod.VerificationError): mod.verify_bundle(b, self.tmp.name)
    def test_rejects_unexpected_matrix_names_before_network(self):
        names = [f"evolucao-absoluta-portable-{os_name}-py{version}"
                 for os_name in ("ubuntu-latest", "windows-latest", "macos-latest")
                 for version in ("3.10", "3.13")]
        names[-1] = "unexpected-artifact"
        bundle = {"repository":mod.REPOSITORY,
                  "run":{"id":2,"head_sha":"a"*40,"status":"completed","conclusion":"success"},
                  "artifacts":[{"id":i+1,"name":name,"digest":"sha256:"+"0"*64,
                                "workflow_run_id":2,"expired":False} for i,name in enumerate(names)]}
        with self.assertRaises(mod.VerificationError):
            mod.verify_bundle(bundle, self.tmp.name)
        self.assertEqual(list(Path(self.tmp.name).glob("*.zip")), [self.good])
    def test_rejects_malformed_digest_before_network(self):
        names = [f"evolucao-absoluta-portable-{os_name}-py{version}"
                 for os_name in ("ubuntu-latest", "windows-latest", "macos-latest")
                 for version in ("3.10", "3.13")]
        bundle = {"repository":mod.REPOSITORY,
                  "run":{"id":2,"head_sha":"a"*40,"status":"completed","conclusion":"success"},
                  "artifacts":[{"id":i+1,"name":name,"digest":"sha256:"+"0"*64,
                                "workflow_run_id":2,"expired":False} for i,name in enumerate(names)]}
        bundle["artifacts"][5]["digest"] = "bad"
        with self.assertRaises(mod.VerificationError):
            mod.verify_bundle(bundle, self.tmp.name)
        self.assertEqual(list(Path(self.tmp.name).glob("*.zip")), [self.good])
    def test_requires_six_artifacts(self):
        b={"repository":mod.REPOSITORY,"run":{"id":2,"status":"completed","conclusion":"success"},"artifacts":[]}
        with self.assertRaises(mod.VerificationError): mod.verify_bundle(b, self.tmp.name)

if __name__ == "__main__": unittest.main()

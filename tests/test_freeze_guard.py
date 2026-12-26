"""Exercise the public CLI in independent temporary projects."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "scripts" / "freeze_guard.py"


class GuardTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.parent = Path(temp.name)
        self.root = self.parent / "project A"
        self.manifest = self.root / "freeze_manifest.json"
        self.call("bootstrap", "--project", 'A "test"')
        self.asset = self.root / "part.step"
        self.asset.write_bytes(b"original")

    def call(self, action, *args, code=0):
        result = subprocess.run(
            [sys.executable, "-X", "utf8", str(CLI), action, "--root", str(self.root), *args],
            cwd=self.parent, capture_output=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def read(self, name="freeze_manifest.json"):
        return json.loads((self.root / name).read_text(encoding="utf-8"))

    def lock(self):
        self.call("lock", "--reason", "approved", "part.step")

    def test_no_example_measurements(self):
        self.assertEqual(self.read()["project"], 'A "test"')
        history = self.read("calibration_history.json")
        self.assertEqual(history["entries"], [])
        self.assertEqual(history["frozen_parameters"], {})
        self.assertEqual(self.read("params.json")["bom_buy"], [])

    def test_empty_is_not_pass(self):
        self.call("verify", code=1)
        self.assertIn("[SKIP]", self.call("verify", "--allow-empty"))
        self.manifest.write_text("{}")
        self.call("verify", "--allow-empty", code=2)

    def test_duplicate_batch_does_not_replace_baseline(self):
        self.lock()
        original = self.manifest.read_bytes()
        self.asset.write_bytes(b"modified")
        self.call("lock", "--reason", "again", "README_2.step", code=2)
        self.call("lock", "--reason", "again", "params.json", "./part.step", code=2)
        self.assertEqual(original, self.manifest.read_bytes())
        self.assertIn("SHA256_MISMATCH", self.call("verify", code=1))
        self.asset.unlink()
        self.assertIn("MISSING", self.call("verify", code=1))

    def test_unlock_retains_old_digest(self):
        self.lock()
        digest = self.read()["locked_assets"]["part.step"]["sha256"]
        self.call("unlock", "--reason", "  ", "part.step", code=2)
        self.call("unlock", "--reason", "revision", "part.step")
        self.asset.write_bytes(b"revision")
        self.lock()
        self.call("verify")
        log, = self.read()["unlock_log"]
        self.assertEqual(log["previous_sha256"], digest)
        self.assertEqual(log["reason"], "revision")

    def test_bootstrap_preserves_json(self):
        self.lock()
        history = self.root / "calibration_history.json"
        history.write_text('{"entries":[1]}')
        before = self.manifest.read_bytes()
        self.call("bootstrap", "--force")
        self.assertEqual(before, self.manifest.read_bytes())
        self.assertEqual(self.read(history.name)["entries"], [1])

    def test_concurrent_writer(self):
        self.lock()
        marker = self.root / "freeze_manifest.json.lock"
        marker.write_text("busy")
        self.call("unlock", "--reason", "revision", "part.step", code=2)
        self.call("verify", code=1)
        self.assertEqual(marker.read_text(), "busy")

    def test_manifest_root(self):
        args = ["--manifest", "records/manifest.json"]
        self.call("init", *args)
        self.assertTrue((self.root / args[1]).exists())
        self.call("lock", *args, "--reason", "approved", "part.step")
        self.call("verify", *args)
        self.assertFalse(self.read()["locked_assets"])

    @unittest.skipUnless(shutil.which("git"), "Git is unavailable")
    def test_strict_workspace(self):
        def git(*args):
            subprocess.run(["git", "-c", "user.name=Tests", "-c", "user.email=test@example.invalid",
                            "-c", "commit.gpgSign=false", *args], cwd=self.root, check=True,
                           capture_output=True)
        self.lock()
        git("init")
        self.assertIn("Uncommitted", self.call("verify", "--check-git", code=1))
        git("add", ".")
        git("commit", "-m", "baseline")
        self.call("verify", "--check-git")
        (self.root / "_changes/task.md").write_text("APPROVED")
        git("add", ".")
        git("commit", "-m", "pending")
        self.assertIn("Pending requests", self.call("verify", "--check-git", code=1))
        self.call("verify")


if __name__ == "__main__":
    unittest.main()

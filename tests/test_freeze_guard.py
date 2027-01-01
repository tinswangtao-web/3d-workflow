"""Exercise the public CLI in independent temporary projects."""
import json
from pathlib import Path
import os
import shutil
import stat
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

    def test_current_delivery_policy_survives_bootstrap(self):
        # Keep the version decision in both the skill and the generated project rules.
        skill = CLI.parents[1] / "SKILL.md"
        for path in (skill, self.root / "AGENTS.md"):
            with self.subTest(path=path):
                text = path.read_text(encoding="utf-8")
                self.assertIn("只有用户明确要求，才新开版本", text)
                self.assertIn("原位更新", text)
                self.assertIn("02 成果", text)
        delivery = self.root / "02 成果"
        self.assertEqual(list(delivery.iterdir()), [])
        model = delivery / "模型.step"
        model.write_bytes(b"current")
        self.call("bootstrap", "--force")
        self.assertEqual(list(delivery.iterdir()), [model])
        self.assertEqual(model.read_bytes(), b"current")

    def test_project_folders_and_delivery(self):
        folders = {"01 参考资料", "02 成果", "03 技术文件", "04 历史版本", "05 临时文件"}
        self.assertEqual({p.name for p in self.root.iterdir() if p.is_dir()}, folders | {"_changes"})
        asset = self.root / "02 成果/01 金属版/CNC 加工/样件.stp"
        asset.parent.mkdir(parents=True)
        asset.write_bytes(b"sample")
        self.call("lock", "--reason", "fixture", asset.relative_to(self.root).as_posix())
        self.call("verify")
        self.call("bootstrap", "--force")
        self.call("verify")

    @unittest.skipUnless(os.name == "nt", "Windows Explorer only")
    def test_clean_root_record_updates(self):
        self.root = self.parent / "新项目"
        self.call("bootstrap", "--clean-root")
        def visible():
            return {p.name for p in self.root.iterdir()
                    if not (p.stat().st_file_attributes & stat.FILE_ATTRIBUTE_HIDDEN)}

        expected = {"01 参考资料", "02 成果", "03 技术文件", "04 历史版本", "05 临时文件"}
        self.assertEqual(visible(), expected)
        before = self.call("review", "AGENTS.md").split("review=")[1].strip()
        # Windows CREATE_ALWAYS rejects hidden files. Open an existing record for update.
        record = self.root / "params.json"
        with record.open("r+b") as f:
            f.write(b'{"project":"updated"}')
            f.truncate()
        self.call("review", "--expect", before, "AGENTS.md", code=1)
        self.call("bootstrap", "--force")
        self.assertEqual(self.read("params.json"), {"project": "updated"})
        (self.root / "02 成果/part.step").write_bytes(b"part")
        self.call("lock", "--reason", "fixture", "02 成果/part.step")
        self.call("verify")
        self.call("unlock", "--reason", "revision", "02 成果/part.step")
        self.assertEqual(visible(), expected)
        note = self.root / "my notes.md"
        note.write_text("keep")
        self.call("bootstrap", "--clean-root")
        self.assertEqual(visible(), expected | {note.name})

    def test_legacy_and_lite_layouts(self):
        self.root = self.parent / "legacy"
        refs = self.root / "References"
        refs.mkdir(parents=True)
        note = refs / "original.md"
        note.write_bytes(b"source")
        self.call("bootstrap")
        self.assertEqual(note.read_bytes(), b"source")
        self.assertFalse((self.root / "01 参考资料").exists())
        self.root = self.parent / "small"
        self.call("bootstrap", "--lite")
        self.assertEqual({p.name for p in self.root.iterdir()}, {"AGENTS.md", "PROJECT_RECORD.md"})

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

    def test_review_during_parallel_work(self):
        self.manifest.unlink()  # A design workspace need not have a freeze manifest.
        baseline = self.call("review", "part.step").split("review=")[1].strip()
        args = ("review", "--expect", baseline, "part.step")
        (self.root / "preview.png").write_bytes(b"unrelated")
        self.call(*args)
        note = self.root / "_changes" / "2026-01-01_1600_试件.md"
        note.write_text("single cup")
        self.assertIn(note.name, self.call(*args, code=1))
        revised = self.call("review", "part.step").split("review=")[1].strip()
        note.write_text("two cups")
        self.call("review", "--expect", revised, "part.step", code=1)
        note.rename(self.root / "archived.md")
        self.call("review", "--expect", revised, "part.step", code=1)
        self.call(*args)
        self.assertFalse(self.manifest.exists())

    def test_review_includes_selected_inputs_and_records(self):
        note = self.root / "Temp notes.md"
        note.write_text("v1")
        files = ("part.step", note.name)
        token = self.call("review", *files).split("review=")[1].strip()
        for path in (note, self.asset, self.root / "PROJECT_RECORD.md", self.root / "params.json"):
            with self.subTest(path=path):
                original = path.read_bytes()
                path.write_bytes(b"new")
                self.call("review", "--expect", token, *files, code=1)
                path.write_bytes(original)
        self.call("review", "--expect", token, *reversed(files))
        self.call("review", "missing.step", code=2)
        (self.parent / "outside").write_bytes(b"unrelated")
        self.call("review", "../outside", code=2)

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

"""Verify skill version counts against small real Git histories."""
from pathlib import Path
import subprocess
import tempfile
import unittest

from tools.skill_versions import sync_versions, with_version


class SkillVersions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.git("init", "-q", "-b", "main")
        for key, value in (("user.name", "Test"), ("user.email", "test@example.invalid"),
                           ("core.autocrlf", "false"), ("commit.gpgsign", "false")):
            self.git("config", key, value)
        self.skill = self.root / "skills/readable-verilog-rtl-implement/SKILL.md"
        self.skill.parent.mkdir(parents=True)
        self.entry = b"---\nname: example\ndescription: Original\n---\n\n# Original body\n"

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, stderr=subprocess.STDOUT)

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-qm", message)

    def version(self):
        return sync_versions(self.root)[0][self.skill.parent.name]

    def test_creation_body_changes_and_metadata_only_commits(self):
        self.skill.write_bytes(self.entry)
        self.assertEqual(self.version(), "1.0.0")
        self.commit("create")
        sync_versions(self.root, write=True)
        self.skill.write_bytes(self.skill.read_bytes().replace(b"description: Original", b"description: Updated"))
        (self.skill.parent / "reference.md").write_text("extra")
        self.commit("update metadata and companion file")
        self.assertEqual(self.version(), "1.0.0")
        self.skill.write_bytes(self.skill.read_bytes().replace(b"\n", b"\r\n"))
        self.commit("change line endings")
        self.assertEqual(self.version(), "1.0.0")
        self.skill.write_bytes(self.skill.read_bytes() + b"Two edits.\r\nAnother line.\r\n")
        self.assertEqual(self.version(), "1.0.0")
        self.commit("change body twice in one commit")
        versions, stale = sync_versions(self.root, write=True)
        self.assertEqual(versions[self.skill.parent.name], "1.0.1")
        self.assertEqual(stale, [self.skill])
        self.commit("synchronize version")
        self.assertEqual(sync_versions(self.root), (versions, []))
        self.skill.write_bytes(self.entry)
        self.commit("restore original body")
        self.assertEqual(self.version(), "1.0.2")

    def test_moved_entry_and_merged_branch(self):
        old = self.root / "skills/readable-verilog-generate/SKILL.md"
        old.parent.mkdir()
        old.write_bytes(self.entry)
        self.commit("create original skill")
        self.git("checkout", "-qb", "feature")
        old.write_bytes(self.entry + b"One.\n")
        self.commit("first body change")
        old.write_bytes(old.read_bytes() + b"Two.\n")
        self.commit("second body change")
        self.git("checkout", "-q", "main")
        self.git("merge", "--no-ff", "-qm", "merge feature", "feature")
        self.skill.write_bytes(old.read_bytes())
        old.unlink()
        self.assertEqual(self.version(), "1.0.2")
        self.commit("move without changing body")
        self.assertEqual(self.version(), "1.0.2")

    def test_edited_merge_counts_once(self):
        self.skill.write_bytes(self.entry)
        self.commit("start")
        self.git("checkout", "-qb", "feature")
        self.skill.write_bytes(self.entry + b"Feature.\n")
        self.commit("feature change")
        self.git("checkout", "-q", "main")
        self.skill.write_bytes(self.entry + b"Main.\n")
        self.commit("main change")
        with self.assertRaises(subprocess.CalledProcessError):
            self.git("merge", "--no-commit", "feature")
        self.skill.write_bytes(self.entry + b"Combined.\n")
        self.commit("resolve both versions")
        self.assertEqual(self.version(), "1.0.3")

    def test_preserves_other_metadata_and_body_bytes(self):
        original = b"\xef\xbb\xbf---\r\nmetadata:\r\n  owner: team\r\nname: demo\r\n---\r\n# Body\r\n---\r\n"
        expected = original.replace(b"  owner:", b'  version: "1.0.7"\r\n  owner:')
        self.assertEqual(with_version(original, "1.0.7"), expected)
        self.assertEqual(with_version(expected, "1.0.8"), expected.replace(b"1.0.7", b"1.0.8"))

    def test_first_body_edit_on_new_release_line_resets_patch(self):
        release = self.root / "VERSION"
        release.write_text("v3.5.3")
        self.skill.write_bytes(self.entry)
        self.commit("create on 3.5")
        self.skill.write_bytes(self.entry + b"One.\n")
        self.commit("edit on creation line")
        self.assertEqual(self.version(), "1.0.1")
        release.write_text("v3.6.0")
        sync_versions(self.root, write=True)
        self.assertEqual(self.version(), "1.0.1")
        self.commit("release changes without body edit")
        before = self.skill.read_bytes()
        self.skill.write_bytes(before + b"Two.\n")
        self.assertEqual(self.version(), "3.6.0")
        self.skill.write_bytes(before)
        self.assertEqual(self.version(), "1.0.1")
        self.skill.write_bytes(before + b"Two.\n")
        sync_versions(self.root, write=True)
        self.commit("first edited body on 3.6")
        self.assertEqual(self.version(), "3.6.0")
        release.write_text("v3.6.1")
        self.skill.write_bytes(self.skill.read_bytes() + b"Three.\n")
        self.assertEqual(self.version(), "3.6.0")
        self.commit("next edit within 3.6")
        self.assertEqual(self.version(), "3.6.1")
        release.write_text("v4.0.0")
        self.skill.write_bytes(self.skill.read_bytes() + b"Four.\n")
        self.assertEqual(self.version(), "4.0.0")
        self.commit("new major and first body edit together")
        self.assertEqual(self.version(), "4.0.0")

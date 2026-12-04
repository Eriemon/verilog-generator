"""Check the WorkBuddy marketplace cache boundary and direct platform installation."""
import json
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from tools.install_suite import MEMBERS, TOTAL, main, package

ROOT = Path(__file__).resolve().parents[2]


@unittest.skipUnless("workbuddy" in json.loads((ROOT / "skills/readable-verilog-generator/scripts/"
                                               "verilog_generator/resources/platforms.json").read_bytes()),
                     "WorkBuddy support ended with v3.3.x")
class WorkBuddyBundle(unittest.TestCase):
    def test_local_marketplace_is_self_contained(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run([sys.executable, "-B", ROOT / "tools/package_workbuddy_plugin.py", "--out-dir", root],
                           check=True, capture_output=True)
            version = (ROOT / "VERSION").read_text().strip().removeprefix("v")
            upload = root / f"workbuddy-readable-verilog-{version}.zip"
            archive = root / f"workbuddy-marketplace-{version}.zip"
            self.assertTrue(all(z.stat().st_size <= 3_000_000 for z in (upload, archive)))
            shallow = root / "upload"
            with ZipFile(upload) as z:
                self.assertTrue(all(n == "SKILL.md" or n.count("/") == 1 for n in z.namelist()))
                z.extractall(shallow)
            uploaded = (shallow / "SKILL.md").read_text(encoding="utf8")
            front, upload_body = uploaded.split("---", 2)[1:]
            self.assertIn("scripts/prepare_suite.py", upload_body)
            canonical_path = ROOT / "skills" / TOTAL / "SKILL.md"
            canonical = canonical_path.read_text(encoding="utf8").split("---", 2)[2].strip()
            title, dispatch_body = canonical.split("\n", 1)
            self.assertTrue(upload_body.strip().startswith(title))
            self.assertIn("| **0. 调度器入口**", dispatch_body)
            self.assertEqual(re.findall(r"^\| (\d+)\. ", dispatch_body, re.M), list("12345678"))
            # Expand the visible links back to the original targets, comparing content as well as their names.
            visible = upload_body[upload_body.index("## 交付与调用顺序"):].strip()
            for link in set(re.findall(r"\]\(([^)]+)\)", dispatch_body)):
                original = (canonical_path.parent / link).resolve()
                relative = original.relative_to(ROOT / "skills")
                flat = shallow / "references" / "--".join(relative.parts)
                self.assertTrue(flat.is_file())
                if original.name == "SKILL.md":
                    for target in re.findall(r"\]\(([^)]+)\)", flat.read_text(encoding="utf8")):
                        if not target.startswith(("#", "https:", "http:")):
                            self.assertTrue((flat.parent / target.split("#")[0]).is_file(), (flat, target))
                else:
                    self.assertEqual(flat.read_bytes(), original.read_bytes())
                visible = visible.replace("](" + flat.relative_to(shallow).as_posix() + ")", "](" + link + ")")
            self.assertEqual(visible, dispatch_body.strip())
            for key in ("name", "display_name", "display_name_en", "description", "description_zh",
                        "description_en", "author", "version"):
                self.assertRegex(front, rf"(?m)^{key}: \S")
            self.assertIn(f'version: "{version}"', front)
            command = [sys.executable, "-B", shallow / "scripts/prepare_suite.py", "--cache-dir", root / "runtime"]
            restored = Path(subprocess.check_output(command, text=True).strip()).parent
            self.assertEqual(Path(subprocess.check_output(command, text=True).strip()).parent, restored)
            with ZipFile(archive) as z:
                z.extractall(root / "market")
            market = root / "market"
            listing = json.loads((market / ".codebuddy-plugin/marketplace.json").read_bytes())
            entry, = listing["plugins"]
            plugin = market / entry["source"]
            manifest = json.loads((plugin / ".codebuddy-plugin/plugin.json").read_bytes())
            self.assertEqual((entry["version"], entry["name"]), (manifest["version"], manifest["name"]))
            skill_root = plugin / manifest["skills"]
            self.assertEqual({p.parent.name for p in skill_root.glob("*/SKILL.md")}, set(MEMBERS))
            for name in MEMBERS:
                self.assertEqual((skill_root / name / "SKILL.md").read_bytes(),
                                 (ROOT / "skills" / name / "SKILL.md").read_bytes())
            for member in MEMBERS:
                for path in (skill_root / member).rglob("*"):
                    if path.is_file():
                        cached = restored / path.relative_to(skill_root)
                        self.assertEqual(cached.read_bytes(), path.read_bytes(), str(cached))
            self.assertFalse(list(plugin.rglob("*.whl")))

    def test_installer_selects_only_workbuddy_desktop(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bundle = root / "release"
            package(ROOT, bundle)
            with patch.object(Path, "home", return_value=root), patch.object(sys, "argv", [
                    "install", "--source", str(bundle), "--platform", "workbuddy", "--json"]):
                self.assertEqual(main(), 0)
            self.assertEqual({p.name for p in (root / ".workbuddy/skills").iterdir()}, set(MEMBERS))
            self.assertTrue((root / ".workbuddy/skills" / TOTAL / "scripts/setup_environment.py").is_file())
            self.assertFalse((root / ".dsh").exists())

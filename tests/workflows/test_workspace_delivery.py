"""工程布局与逐源说明的独立验收。"""
from pathlib import Path
import os
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from verilog_generator.manuals.delivery import SECTIONS, audit, fingerprint, publish, publish_final_spec
from verilog_generator.workspaces.layout import DIRECTORIES, workspace


class WorkspaceDelivery(unittest.TestCase):
    def test_tool_projects_are_preserved_outside_the_source_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertIn("prj", workspace(root)["missing"])
            self.assertFalse((root / "prj").exists())
            self.assertTrue(workspace(root, initialize=True)["passed"])
            for tool, file in (("vivado", "build.xpr"), ("vcs", "generated.v"), ("dc", "run.tcl")):
                folder = root / "prj" / tool
                folder.mkdir()
                (folder / file).write_text("tool project fixture")
            result = workspace(root, initialize=True)
            self.assertTrue(result["passed"], result["issues"])
            self.assertEqual(result["sources"], [])
            self.assertEqual((root / "prj/vcs/generated.v").read_text(), "tool project fixture")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "prj").write_text("occupied")
            result = workspace(root, initialize=True)
            self.assertFalse(result["passed"])
            self.assertTrue(any("prj" in issue for issue in result["issues"]))
            self.assertEqual((root / "prj").read_text(), "occupied")

    def test_hung_automatic_export_retries_only_clean_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            source = root / "unit.sh"
            source.write_text("exit 0")
            manual = root / "docs/unit.sh.md"
            manual.write_text(f"<!-- source-sha256: {fingerprint(source)} -->\n" +
                              "".join(f"## {heading}\nRun the script.\n" for heading in SECTIONS),
                              encoding="utf-8")
            attempted = []

            def hung_then_unavailable(command, **kwargs):
                stage = Path(command[command.index("-Directory") + 1])
                attempted.append(stage)
                if len(attempted) == 1:
                    (stage / "spec.doc").write_bytes(b"incomplete")
                    (stage / ".render-busy.html").touch()
                    raise subprocess.TimeoutExpired(command, kwargs["timeout"])
                self.assertEqual(command[command.index("-Backend") + 1], "LibreOffice")
                self.assertNotEqual(stage, attempted[0])
                self.assertEqual({p.name for p in stage.iterdir()}, {"manual.md", "spec.md", "unit.sh.md"})
                return subprocess.CompletedProcess(command, 1, b"", b"writer unavailable")

            with patch.dict(os.environ, READABLE_VERILOG_DOC_BACKEND="Auto"), \
                 patch("sys.platform", "win32"), \
                 patch("shutil.which", return_value="pwsh"), \
                 patch("subprocess.run", side_effect=hung_then_unavailable):
                with self.assertRaisesRegex(ValueError, "writer unavailable"):
                    publish(root, [manual], [source.name])
            self.assertEqual(len(attempted), 2)
            self.assertFalse(list((root / "docs/release").iterdir()))

    def test_script_ownership_and_final_spec_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace(root, initialize=True)
            for name in ("build.bat", "launch.ps1", "simulate.sh"):
                (root/"scripts"/name).write_text("")
            (root/"scripts/run").write_text("#!/bin/sh\nexit 0")
            old = root/"sim/old.sh"
            old.write_text("exit 0")
            self.assertFalse(workspace(root)["passed"])
            old.rename(root/"scripts/old.sh")
            layout = workspace(root)
            self.assertTrue(layout["passed"], layout)
            self.assertIn("scripts/run", layout["sources"])
            self.assertIn("docs/scripts/launch.ps1.md", [r["document"] for r in audit(root,layout["sources"])["files"]])
            archive = root/"docs/release/demo"
            (archive/"media").mkdir(parents=True)
            for n in ("spec.pdf","spec.doc","media/demo.svg"):
                (archive/n).write_bytes(n.encode())
            (archive/"spec.md").write_text("![时序](<media/demo.svg>)", encoding="utf8")
            hashes = {p.relative_to(archive).as_posix():fingerprint(p) for p in archive.rglob("*") if p.is_file()}
            for _ in range(2):
                self.assertEqual(len(publish_final_spec(root, archive, hashes)),3)
            self.assertEqual((root/"spec/media/demo.svg").read_bytes(), (archive/"media/demo.svg").read_bytes())
            (root/"spec/spec.md").write_text("user edit")
            with self.assertRaisesRegex(ValueError, "独立修改"):
                publish_final_spec(root, archive, hashes)
            self.assertEqual((root/"spec/spec.md").read_text(), "user edit")
    def test_structure_and_colliding_basenames(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertFalse(workspace(root)["passed"])
            self.assertTrue(workspace(root, initialize=True)["passed"])
            self.assertTrue(all((root/d).is_dir() for d in DIRECTORIES))
            for folder in ("rtl/a", "rtl/b"):
                (root/folder).mkdir()
                (root/folder/"unit.v").write_text("module unit(input a,output y);assign y=a;endmodule")
            misplaced = root/"tools/misplaced.v"
            misplaced.write_text("module wrong;endmodule")
            layout = workspace(root)
            self.assertFalse(layout["passed"])
            self.assertTrue(misplaced.exists())
            rows = audit(root,layout["sources"],prepare=True)["files"]
            self.assertEqual([r["document"] for r in rows],["docs/rtl/a/unit.v.md","docs/rtl/b/unit.v.md"])
            self.assertTrue(all(r["issues"] for r in rows))
            self.assertTrue((root/"docs/rtl/a").is_dir())

    def test_incomplete_stale_and_qualified_python_methods(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            workspace(root,initialize=True)
            source=root/"tools/scale.py"
            source.write_text("class Scale:\n    def apply(self,x):\n        return x*2\n")
            row=audit(root,["tools/scale.py"])["files"][0]
            doc=root/row["document"]
            doc.write_text(f"# tools/scale.py\n<!-- source-sha256: {row['sha256']} -->\n"
                           "## 职责与接口\nScale.apply(x) 接受整数并返回两倍整数，无文件副作用。\n"
                           "## 实现与时序\n使用整数乘法，无状态。\n## 边界与失败\n负数保留符号。\n"
                           "## 复现与验证\n实现返回 x*2，输入 -3 应返回 -6。",encoding="utf8")
            self.assertTrue(audit(root,[row["source"]])["passed"])
            source.write_text(source.read_text()+"\n")
            self.assertFalse(audit(root,[row["source"]])["passed"])

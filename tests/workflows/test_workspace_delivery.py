"""工程布局与逐源说明的独立验收。"""
from pathlib import Path
import os
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from verilog_generator.manuals.delivery import SECTIONS, audit, compile_manuals, fingerprint, manual_audit, publish, publish_final_spec
from verilog_generator.workspaces.layout import DIRECTORIES, workspace


class WorkspaceDelivery(unittest.TestCase):
    def design_guide(self, root, inventory):
        stamp = manual_audit(root, inventory)["design_manual"]["sha256"]
        picture = root / "docs/path.svg"
        picture.write_text('<svg xmlns="http://www.w3.org/2000/svg"><text x="2" y="12">a,b → AND → y</text></svg>',
                           encoding="utf8")
        book = root / "docs/manual.md"
        book.write_text(f"""# 与门
<!-- design-sha256: {stamp} -->
## 引言
本例用于说明组合接口。
## 功能概述
两个输入均为高时输出为高。
![逻辑图](path.svg)
## 模块使用说明
![接口](path.svg)
| 信号 | 用途 |
|---|---|
| a,b | 输入 |
| y | 输出 |
```verilog
gate u_gate(.a(a), .b(b), .y(y));
```
## 详细设计
用按位与计算结果，不含寄存器。
## 组合逻辑行为
| a | b | y |
|---|---|---|
| 1 | 1 | 1 |
| 0 | 1 | 0 |
## 仿真与功能验证
遍历四种输入并在输出稳定后逐项比较。
## 设计约束与使用限制
仅对确定的二值输入定义。
## 结论
接收方在组合结果稳定后采样。
""", encoding="utf8")
        return book

    def test_design_book_is_independent_and_bound(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace(root, initialize=True)
            inventory = ["rtl/gate.v"]
            source = root / inventory[0]
            source.write_text("module gate(input a,b,output y); assign y=a&b; endmodule")
            (root / "docs/rtl").mkdir(exist_ok=True)
            (root / "docs/rtl/gate.v.md").write_text(
                f"# rtl/gate.v\n<!-- source-sha256: {fingerprint(source)} -->\n"
                + "".join(f"## {section}\ngate 的 a 和 b 驱动 y。\n" for section in SECTIONS), encoding="utf8")
            check = manual_audit(root, inventory)
            self.assertFalse(check["passed"])
            self.assertFalse(check["files"][0]["issues"])
            book = self.design_guide(root, inventory)
            self.assertTrue(manual_audit(root, inventory)["passed"])
            original = book.read_text(encoding="utf8")
            for changed in (original.replace("## 组合逻辑行为", "## 时序说明"),
                            original.replace("![接口](path.svg)", ""),
                            original.replace("```verilog", "```text"),
                            original.replace("## 详细设计", "## 详细设计\n### 状态机设计")):
                book.write_text(changed, encoding="utf8")
                self.assertTrue(manual_audit(root, inventory)["design_manual"]["issues"])
            book.write_text(original.replace("## 组合逻辑行为", "### 状态机设计\n![状态转移](path.svg)")
                            + "\n## 时序说明\n![时序](path.svg)\n", encoding="utf8")
            self.assertTrue(manual_audit(root, inventory)["passed"])
            book.write_text(original, encoding="utf8")
            source.write_text(source.read_text() + "\n")
            self.assertTrue(manual_audit(root, inventory)["design_manual"]["issues"])

    def test_manual_chapters_and_reference_numbers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace(root, initialize=True)
            stage = root / "delivery"
            stage.mkdir()
            library = "WaveDrom contributors, *WaveDrom*, ver. 3.6.1, GitHub. Accessed: Dec. 29, 2026. [Online]. Available: <https://github.com/wavedrom/wavedrom>"
            article = "G. A. Constantinides, P. Y. K. Cheung, and W. Luk, “Wordlength optimization for linear digital signal processing,” *IEEE Trans. Comput.-Aided Design Integr. Circuits Syst.*, vol. 22, no. 10, pp. 1432–1442, Oct. 2003, doi: [10.1109/TCAD.2003.818119](https://doi.org/10.1109/TCAD.2003.818119)."
            inventory = ["tools/first.py", "tools/second.py"]
            for i, rel in enumerate(inventory):
                source = root / rel
                source.write_text("value = 1\n")
                target = root / "docs" / (rel + ".md")
                target.parent.mkdir(parents=True, exist_ok=True)
                body = f"# {rel}\n" + "".join(f"## {heading}\n说明。\n" for heading in SECTIONS)
                body += "实际使用 [1]。\n\n```python\n# 保持原注释 [1]\nx = a[1]\n```\n"
                body += "信号 a[1] 与 `x[1]`。\n"
                if i:
                    body += "另一来源 [2]。\n## 参考资料\n[1] " + article + "\n[2] " + library
                else:
                    body += "## 参考资料\n[1] " + library
                target.write_text(body + f"\n<!-- source-sha256: {fingerprint(source)} -->", encoding="utf8")
            checked = audit(root, inventory)
            self.assertTrue(checked["passed"], checked)
            book_path = self.design_guide(root, inventory)
            with book_path.open("a", encoding="utf8") as f:
                f.write("\n**图 1　逻辑图**\n\n**图 2　接口图**\n\n**表 1　输入输出**\n\n**表 2　例表**\n")
                f.write("\n波形工具 [1]。\n\n## 参考资料\n[1] " + library + "\n")
            compile_manuals(root, stage, checked["files"])
            book = (stage / "manual.md").read_text(encoding="utf8")
            second = (stage / "tools/second.py.md").read_text(encoding="utf8")
            self.assertIn("## 模块使用说明", book)
            self.assertIn("| 插图目录 |", book)
            self.assertIn("| 表格目录 |", book)
            self.assertNotIn("tools/second.py", book)
            self.assertNotIn("Constantinides", book)
            self.assertEqual(book.count("https://github.com/wavedrom/wavedrom"), 1)
            self.assertIn("# 保持原注释 [1]\nx = a[1]", second)
            self.assertIn("信号 a[1] 与 `x[1]`", second)
            self.assertIn("[1] " + article, second)
            self.assertIn("[2] " + library, second)
            self.assertIn(fingerprint(source), second)
            target.write_text(body.replace(library, "GitHub") + f"\n<!-- source-sha256: {fingerprint(source)} -->",
                              encoding="utf8")
            self.assertFalse(audit(root, inventory)["passed"])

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

    def test_word_timeout_preserves_diagnostic_and_never_switches_backend(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            source = root / "unit.sh"
            source.write_text("exit 0")
            manual = root / "docs/unit.sh.md"
            manual.write_text(f"<!-- source-sha256: {fingerprint(source)} -->\n" +
                              "".join(f"## {heading}\nRun the script.\n" for heading in SECTIONS),
                              encoding="utf-8")
            self.design_guide(root, [source.name])
            attempted = []

            def hung(command, **kwargs):
                attempted.append(command)
                self.assertEqual(command[command.index("-Backend")+1], "word")
                raise subprocess.TimeoutExpired(command, kwargs["timeout"])

            with patch("sys.platform", "win32"), patch.dict(os.environ, READABLE_VERILOG_DOC_BACKEND="Auto"), \
                 patch("shutil.which", return_value="pwsh"), \
                 patch("subprocess.run", side_effect=hung):
                with self.assertRaisesRegex(ValueError, "word 导出超时"):
                    publish(root, [manual], [source.name])
            self.assertEqual(len(attempted), 1)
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

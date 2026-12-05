"""从发布载荷在隔离平台根中安装所有入口。"""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import venv
from unittest.mock import patch

from tools.install_suite import MEMBERS, TOTAL, install, main, members, package, source_receipt

ROOT = Path(__file__).resolve().parents[2]


class SuiteInstallation(unittest.TestCase):
    def test_clone_receipt_installs_only_verified_payload_across_line_endings(self):
        with tempfile.TemporaryDirectory() as tmp:
            checkout, target = Path(tmp, "checkout"), Path(tmp, "platform", TOTAL)
            package(ROOT, checkout)
            receipt = source_receipt(checkout, members(checkout))
            (checkout / "RELEASE_RECEIPT.json").write_text(json.dumps(receipt), encoding="utf8")
            (checkout / "tests").mkdir()
            (checkout / "tests/local.py").write_text("# development only")
            skill = checkout / "skills" / TOTAL / "SKILL.md"
            skill.write_bytes(skill.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
            self.assertEqual(install(checkout, target, False, False)["version"], receipt["version"])
            self.assertFalse((target / "tests").exists())
            skill.write_bytes(skill.read_bytes() + b"modified")
            with self.assertRaisesRegex(ValueError, "manifest"):
                install(checkout, target, True, True)

    def test_standard_release_carries_wheels_once(self):
        with tempfile.TemporaryDirectory() as work:
            bundle = Path(work, "release")
            package(ROOT, bundle)
            tag = (bundle / "VERSION").read_text().strip()
            version = re.escape(tag.removeprefix("v"))
            receipt = json.loads((bundle / "RELEASE_RECEIPT.json").read_bytes())
            self.assertEqual(receipt["version"], tag)
            self.assertFalse(list(bundle.rglob(".codebuddy-plugin")))
            self.assertFalse(any(".codebuddy-plugin" in Path(name).parts for name in receipt["files"]))
            for filename in ("pyproject.toml", "CITATION.cff"):
                with self.subTest(filename=filename):
                    self.assertRegex((bundle / filename).read_text(encoding="utf-8"),
                                     rf'(?m)^version\s*[:=]\s*"{version}"\s*$')
            for filename in ("README.md", "README-EN.md"):
                with self.subTest(filename=filename):
                    readme = (bundle / filename).read_text(encoding="utf-8")
                    self.assertIn(f"/badge/version-{tag}-", readme)
                    self.assertRegex(readme, rf"(?m)^\s*version\s*=\s*\{{{version}\}},")
            relative = Path("assets/offline/windows-x64-cp311/wheelhouse")
            expected = {p.name for p in (ROOT / relative).glob("*.whl")}
            self.assertTrue(expected)
            self.assertEqual({p.relative_to(bundle) for p in bundle.rglob("*.whl")},
                             {relative / name for name in expected})
            self.assertEqual(list(bundle.rglob("RELEASE_RECEIPT.json")), [bundle / "RELEASE_RECEIPT.json"])
            self.assertEqual(list(bundle.rglob("install.bat")), [bundle / "install.bat"])
            bus = bundle / "skills/readable-verilog-bus"
            self.assertFalse((bus / "scripts/interfaces/profiles").exists())
            self.assertTrue((bus / "references/profiles/serial/uart.md").is_file())
            self.assertTrue(install(bundle, Path(work, "target", TOTAL), True, False)["dry_run"])
            with next((bundle / relative).glob("*.whl")).open("ab") as handle:
                handle.write(b"changed")
            with self.assertRaises(ValueError):
                install(bundle, Path(work, "target", TOTAL), True, False)

    def test_menu_selects_only_the_requested_platform(self):
        with tempfile.TemporaryDirectory() as work:
            profile = Path(work)
            bundle = profile / "release"
            package(ROOT, bundle)
            with patch.object(sys, "argv", ["install", "--source", str(bundle)]), \
                    patch.object(sys.stdin, "isatty", return_value=True), \
                    patch.object(Path, "home", return_value=profile), \
                    patch("builtins.input", side_effect=["", "9", "4", "n"]):
                self.assertEqual(main(), 2)
                self.assertEqual(main(), 2)
                self.assertEqual(set(profile.iterdir()), {bundle})
                self.assertEqual(main(), 0)
            self.assertEqual(set(profile.iterdir()), {bundle, profile / ".dsh"})
            self.assertEqual({p.name for p in (profile / ".dsh/skills").iterdir()}, set(MEMBERS))
            self.assertFalse((profile / ".dsh/skills" / TOTAL / ".venv").exists())

    def test_incomplete_installed_environment_lists_missing_pins_and_declining_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp, "bundle")
            target = Path(tmp, "platform", TOTAL)
            package(ROOT, bundle)
            install(bundle, target, False, False)
            venv.EnvBuilder(with_pip=False).create(target / ".venv")
            pins = (target / "requirements.txt").read_text().splitlines()
            argv = ["install", "--source", str(bundle), "--platform", "deepseek",
                    "--target-dir", str(target), "--replace", "--yes"]
            with patch.object(sys.stdin, "isatty", return_value=True):
                output = io.StringIO()
                with patch.object(sys, "argv", argv + ["--json"]), redirect_stdout(output):
                    self.assertEqual(main(), 1)
                env = json.loads(output.getvalue())["environment"]
                self.assertEqual(env["status"], "incomplete")
                for pin in pins:
                    self.assertIn(pin, env["diagnostic"])

                errors = io.StringIO()
                with patch.object(sys, "argv", argv), patch("builtins.input", return_value="n") as prompt, \
                        redirect_stdout(io.StringIO()), redirect_stderr(errors):
                    self.assertEqual(main(), 1)
                self.assertIn("Repair the shared environment", prompt.call_args.args[0])
                for pin in pins:
                    self.assertIn(pin, errors.getvalue())

    def test_environment_prompt_uses_installed_target(self):
        with tempfile.TemporaryDirectory() as work:
            bundle = Path(work, "release")
            target = Path(work, "platform", "我的技能")
            package(ROOT, bundle)
            with patch.object(sys, "argv", ["install", "--source", str(bundle), "--platform", "deepseek",
                                           "--target-dir", str(target)]), \
                    patch.object(sys.stdin, "isatty", return_value=True), \
                    patch("builtins.input", side_effect=["?", "y"]), \
                    patch("tools.install_suite.check_document_export", return_value={"status": "detected", "detail": "test"}), \
                    patch("subprocess.run", return_value=subprocess.CompletedProcess([], 1)) as setup:
                self.assertEqual(main(), 1)
            setup.assert_called_once_with([sys.executable, "-B", str(target / "scripts/setup_environment.py"),
                                           "--env-dir", str(target / ".venv")])
            self.assertTrue((target / "SKILL.md").is_file())
            self.assertFalse((target.parent / ".readable-verilog-install.lock").exists())

    def test_arbitrary_package_and_main_target_directory(self):
        with tempfile.TemporaryDirectory() as work:
            source = Path(work, "随意命名 release")
            target = Path(work, "我的 RTL 工具")
            package(ROOT, source)
            self.assertTrue(install(source, target, True, False)["dry_run"])
            self.assertFalse(target.exists())
            install(source, target, False, False)
            self.assertTrue((target / "SKILL.md").is_file())
            self.assertFalse((target.parent / TOTAL).exists())
            code = ("import sys,pathlib;sys.path.insert(0,sys.argv[1]);"
                    "from verilog_generator.checks import design;"
                    "assert pathlib.Path(design.__file__).resolve().is_relative_to(pathlib.Path(sys.argv[2]))")
            result = subprocess.run([sys.executable, "-I", "-B", "-c", code, str(target / "scripts"),
                                     str(target.parent / "readable-verilog-review")], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_two_members_cannot_share_one_target(self):
        with tempfile.TemporaryDirectory() as work:
            source = Path(work, "release")
            target = Path(work, "platform", "readable-verilog-review")
            package(ROOT, source)
            with self.assertRaises(ValueError):
                install(source, target, True, False)
            self.assertFalse(target.parent.exists())

    def test_skill_directories_carry_runtime_without_installer(self):
        with tempfile.TemporaryDirectory() as work:
            copied = Path(work, "skills")
            shutil.copytree(ROOT / "skills", copied, ignore=shutil.ignore_patterns(".venv", "__pycache__"))
            total = copied / TOTAL
            optimizers = {"readable-verilog-branch-simplify", "readable-verilog-compare-optimize",
                          "readable-verilog-compact", "readable-verilog-pipeline", "readable-verilog-classify"}
            self.assertTrue(optimizers.issubset(MEMBERS))
            for member in MEMBERS:
                if member == "readable-verilog-fpga":
                    for link in re.findall(r"\]\((references/[^)]+)\)", (copied / member / "SKILL.md").read_text(encoding="utf8")):
                        self.assertTrue((copied / member / link).is_file(), link)
                elif member in optimizers or member in {"readable-verilog-fsm", "readable-verilog-always",
                                                        "readable-verilog-generate-block", "readable-verilog-function",
                                                        "readable-verilog-task"}:
                    entry = copied / member / "SKILL.md"
                    self.assertIn(f"name: {member}", entry.read_text(encoding="utf8"))
                    for link in re.findall(r"\]\((\.\./[^)]+)\)", entry.read_text(encoding="utf8")):
                        self.assertTrue((entry.parent / link).is_file(), link)
                else:
                    self.assertTrue(list((copied / member / "scripts").rglob("*.py")), member)
            for rel in ("scripts/verilog_generator/__main__.py", "scripts/verilog_generator/resources/platforms.json",
                        "scripts/setup_environment.py", "requirements.txt"):
                self.assertTrue((total / rel).is_file(), rel)
            rtl = Path(work, "unit.v")
            shutil.copyfile(ROOT / "assets/examples/readme/axis_packet_meter.v", rtl)
            code = ("import sys,pathlib,importlib;sys.path.insert(0,sys.argv.pop(1));"
                    "import verilog_generator as pkg;"
                    "skills=pathlib.Path(sys.path[0]).parents[1];"
                    "owners={'workflows.full':'generate','edits.comments':'edit','formatting.render':'format',"
                    "'checks.design':'review','verification.simulate':'verify',"
                    "'specs.specification':'spec','models.golden':'model','debugging.locate':'debug',"
                    "'workspaces.layout':'workspace','manuals.delivery':'manual','interfaces.catalog':'bus'};"
                    "assert pathlib.Path(pkg.__file__).resolve().is_relative_to(pathlib.Path(sys.path[0]));"
                    "assert all(pathlib.Path(importlib.import_module('verilog_generator.'+module).__file__)"
                    ".is_relative_to(skills/('readable-verilog-'+role)/'scripts') for module,role in owners.items());"
                    "from verilog_generator.__main__ import main;sys.exit(main(sys.argv[1:]))")
            run = subprocess.run([sys.executable, "-I", "-B", "-c", code, str(total / "scripts"), "review", str(rtl)],
                                 cwd=work, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertTrue(json.loads(run.stdout)["passed"])

    def test_install_update_and_receipt(self):
        with tempfile.TemporaryDirectory() as work:
            bundle = Path(work, "release")
            target = Path(work, "platform", "skills", TOTAL)
            package(ROOT, bundle)
            install(bundle, target, True, False)
            self.assertFalse(target.exists())
            install(bundle, target, False, False)
            self.assertEqual({p.name for p in target.parent.iterdir()}, set(MEMBERS))
            personal = target / "local-notes.txt"
            personal.write_text("keep", encoding="utf-8")
            environment = target / ".venv"
            environment.mkdir()
            (environment / "pyvenv.cfg").write_text("local marker")
            install(bundle, target, False, True)
            self.assertEqual(personal.read_text(), "keep")
            self.assertEqual((environment / "pyvenv.cfg").read_text(), "local marker")
            rtl = Path(work, "capture.v")
            rtl.write_text("module capture(input clk,input x,output reg y);always @(posedge clk)y<=x;endmodule")
            run = subprocess.run([sys.executable, "-B", "-m", "verilog_generator", "review", str(rtl)],
                                 cwd=target / "scripts", capture_output=True, text=True)
            self.assertEqual(run.returncode, 1, run.stderr + run.stdout)
            report = json.loads(run.stdout)
            self.assertTrue(report["structural_passed"])
            self.assertFalse(report["comments_passed"])
            self.assertIn("header.missing", {item["rule"] for item in report["findings"]})
            (bundle / "VERSION").write_text("changed")
            with self.assertRaises(ValueError):
                install(bundle, target, False, True)

    def test_mid_install_restores_all_members(self):
        with tempfile.TemporaryDirectory() as work:
            bundle = Path(work, "release")
            target = Path(work, "platform", "skills", TOTAL)
            package(ROOT, bundle)
            install(bundle, target, False, False)
            marker = target / ".venv"
            marker.mkdir()
            (marker / "pyvenv.cfg").write_text("old")
            rename = Path.rename
            victim = MEMBERS[2]
            def fail_one_move(source, destination):
                if source.name == victim and source.parent.name.startswith(".readable-verilog-stage-") and destination.parent == target.parent:
                    raise OSError("injected rename failure")
                return rename(source, destination)
            with patch.object(Path, "rename", fail_one_move), self.assertRaises(OSError):
                install(bundle, target, False, True)
            self.assertEqual((marker / "pyvenv.cfg").read_text(), "old")
            self.assertEqual({p.name for p in target.parent.iterdir()}, set(MEMBERS))

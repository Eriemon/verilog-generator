"""确保运行时检查只读，重复调用不会触发安装。"""
import json
import os
from pathlib import Path
import runpy
import subprocess
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
from tools.install_suite import install, package


ROOT = Path(__file__).resolve().parents[2]
setup = runpy.run_path(str(ROOT / "skills/readable-verilog-generator/scripts/setup_environment.py"))


class EnvironmentReuse(unittest.TestCase):
    def test_offline_package_requires_the_locked_backend_wheel(self):
        wheels = ROOT / "assets/offline/windows-x64-cp311/wheelhouse"
        with tempfile.TemporaryDirectory() as tmp:
            partial = Path(tmp, "wheelhouse")
            partial.mkdir()
            shutil.copy2(next(wheels.glob("pyslang-*.whl")), partial)
            dest = Path(tmp, "package")
            with self.assertRaisesRegex(ValueError, "nanobind-backend==1.0.0"):
                package(ROOT, dest, partial)
            self.assertFalse(dest.exists())
    def test_one_command_reports_independent_installation_failures(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            bundle, owner = work / "release", work / "platform" / "custom-owner"
            package(ROOT, bundle)
            install(bundle, owner, False, False)
            missing = owner.parent / "readable-verilog-format/scripts/formatting/render.py"
            missing.unlink()
            env = work / "missing-env"
            command = [sys.executable, "-B", str(owner / "scripts/check_environment.py"), "--env-dir", str(env)]
            run = subprocess.run(command, cwd=work, env=dict(os.environ, PATH=""), capture_output=True)
            self.assertEqual(run.returncode, 1, run.stderr)
            result = json.loads(run.stdout)
            self.assertFalse(result["passed"])
            self.assertEqual(set(result["checks"]), {"layout", "python", "icarus", "wavedrom", "document_export"})
            self.assertIn(str(missing), result["checks"]["layout"]["missing_or_invalid"])
            self.assertTrue(all(not item["passed"] and item["action"] for item in result["checks"].values()))
            self.assertFalse(env.exists())
            self.assertFalse(missing.exists())

    def test_check_missing_environment_creates_nothing(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary, "private", "env")
            with self.assertRaises(ValueError):
                setup["configure"](target, None, None, True)
            self.assertFalse(target.parent.exists())

    @unittest.skipUnless((Path(sys.prefix) / "tools/iverilog").is_dir(), "需要套件环境")
    def test_ready_environment_returns_without_installing(self):
        with patch("subprocess.run", wraps=subprocess.run) as commands:
            python = setup["configure"](Path(sys.prefix), None, Path("missing-wheelhouse"), False)
        self.assertEqual(python.resolve(), Path(sys.executable).resolve())
        self.assertEqual(commands.call_count, 1)
        self.assertIn("-IB", commands.call_args.args[0])

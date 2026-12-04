import json
import os
from pathlib import Path
import subprocess
import sys
import sysconfig
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]


@unittest.skipUnless("workbuddy" in json.loads((ROOT / "skills/readable-verilog-generator/scripts/"
                                               "verilog_generator/resources/platforms.json").read_bytes()),
                     "WorkBuddy support ended with v3.3.x")
@unittest.skipUnless(sysconfig.get_platform() == "win-amd64" and sys.version_info[:2] == (3, 11),
                     "requires Windows x64 CPython 3.11")
class WindowsCompanion(unittest.TestCase):
    def test_store_bootstrap_and_large_rtl_in_chinese_paths(self):
        self.check_store_setup(online=False)

    @unittest.skipUnless(os.environ.get("RVG_TEST_ONLINE_ICARUS") == "1", "explicit upstream download test")
    def test_missing_companion_downloads_and_simulates(self):
        self.check_store_setup(online=True)

    def check_store_setup(self, online):
        with tempfile.TemporaryDirectory(prefix="中文 路径 ") as temporary:
            work = Path(temporary)
            subprocess.run([sys.executable, "-B", ROOT / "tools/package_workbuddy_plugin.py", "--out-dir", work],
                           check=True, capture_output=True, timeout=120)
            store, = work.glob("workbuddy-readable-verilog-*.zip")
            with ZipFile(store) as archive:
                self.assertFalse(any(n.endswith((".tgz", ".tar.gz", ".exe", ".whl", ".zip")) for n in archive.namelist()))
                archive.extractall(work / "上架技能")
            env = {k: v for k, v in os.environ.items()
                   if not k.startswith("CONDA") and k not in {"PYTHONHOME", "PYTHONPATH"}}
            env.update(PATH=str(Path(os.environ["SystemRoot"]) / "System32"), PIP_NO_INDEX="1",
                       PYTHONUTF8="1", READABLE_VERILOG_ENV=str(work / "隔离 环境"))
            if online:
                (work / "workbuddy-offline-windows-x64-cp311.zip").unlink()
                env["PIP_FIND_LINKS"] = (ROOT / "assets/offline/windows-x64-cp311/wheelhouse").as_uri()
            def run(command):
                result = subprocess.run(command, cwd=work, env=env, capture_output=True,
                                        encoding="utf-8", errors="replace", timeout=180)
                self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
                if "--setup" in command:
                    self.assertEqual("Downloading pinned Windows x64 runtime" in result.stderr, online)
                return result.stdout
            run([sys.executable, "-B", work / "上架技能/scripts/prepare_suite.py", "--setup",
                 "--cache-dir", work / "技能 缓存"])
            rtl = work / "计数 验收.v"
            rtl.write_text("module probe;\n" + "".join(f"localparam K{i} = {i};\n" for i in range(4096)) +
                           'initial if(K4095==4095) $display("PASS"); else $display("FAIL");\nendmodule\n',
                           encoding="ascii")
            report = json.loads(run([work / "隔离 环境/Scripts/python.exe", "-B", "-m", "verilog_generator",
                                     "verify", rtl, "--top", "probe", "--run", "--pass-marker", "PASS",
                                     "--fail-marker", "FAIL", "--report-dir", work / "报告"]))
            self.assertGreater(rtl.stat().st_size, 100_000)
            self.assertEqual(report["functional_verdict"], "pass")
            self.assertTrue(Path(report["report_path"]).is_file())

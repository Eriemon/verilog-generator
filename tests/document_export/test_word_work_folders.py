"""确认 Word 工作目录故障在启动 COM 和改变成品之前被报告。"""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


EXPORT = (Path(__file__).resolve().parents[2] /
          "skills/readable-verilog-manual/scripts/manuals/export_documents.ps1")


@unittest.skipUnless(os.name == "nt" and shutil.which("pwsh"), "需要 Windows 和 PowerShell 7")
class WordWorkFolders(unittest.TestCase):
    def test_blocked_word_activation_times_out_before_writing_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script = root / "export.ps1"
            source = EXPORT.read_text(encoding="utf-8-sig")
            activation = "New-Object -ComObject Word.Application"
            self.assertEqual(source.count(activation), 1)
            script.write_text(source.replace(activation, "Start-Sleep -Seconds 90"), encoding="utf-8")
            (root / "spec.md").write_text("# Test", encoding="utf-8")
            (root / "spec.doc").write_bytes(b"previous output")
            run = subprocess.run(["pwsh", "-NoProfile", "-NonInteractive", "-File", str(script),
                                  "-Directory", str(root), "-Backend", "Word"], capture_output=True, timeout=65)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn(b"Word startup timed out", run.stderr)
            self.assertEqual((root / "spec.doc").read_bytes(), b"previous output")
            self.assertFalse((root / "spec.pdf").exists())
            self.assertFalse(list(root.glob(".render-*")))

    def test_invalid_process_temp_reports_path_before_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            invalid = root / "temp-is-a-file"
            invalid.write_text("keep")
            (root / "spec.md").write_text("# Test", encoding="utf-8")
            (root / "spec.doc").write_bytes(b"previous output")
            env = dict(os.environ, TEMP=str(invalid), TMP=str(invalid))
            for args in (["-CheckWordFolders"], ["-Directory", str(root), "-Backend", "Word"]):
                with self.subTest(args=args):
                    run = subprocess.run(["pwsh", "-NoProfile", "-NonInteractive", "-File", str(EXPORT), *args],
                                         env=env, capture_output=True, timeout=30)
                    self.assertNotEqual(run.returncode, 0)
                    self.assertIn(b"temp-is-a-file", run.stderr)
                    self.assertEqual((root / "spec.doc").read_bytes(), b"previous output")
                    self.assertFalse((root / "spec.pdf").exists())
                    self.assertFalse(list(root.glob(".render-*")))

"""Exercise the export entry point when Word refuses to open HTML as a document."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


EXPORT = (Path(__file__).resolve().parents[2] /
          "skills/readable-verilog-manual/scripts/manuals/export_documents.ps1")

ROOT_IMAGE = Path(__file__).resolve().parents[2] / "skills/readable-verilog-spec/references/hold.svg"

# PowerShell renders real files; tests control Word and optional cmdlet discovery.
DRIVER = """
if ($env:HIDE_MARKDOWN -eq '1') {
    function Get-Command($Name, $CommandType, $ErrorAction) {
        if ($Name -eq 'ConvertFrom-Markdown') { return }
        Microsoft.PowerShell.Core\\Get-Command @PSBoundParameters
    }
}
function New-Object($ComObject) {
    if ($ComObject -ne 'Word.Application') { throw "unexpected COM class" }
    $docs = [pscustomobject]@{}
    $docs | Add-Member ScriptMethod Open {
        if ($env:REAL_IMPORT -ne '1') {
            [IO.File]::Copy($args[0], (Join-Path $env:EXPORT_ROOT 'observed.html'))
            $global:locked = [IO.File]::OpenRead($args[0])
        }
        throw 'open-event-error'
    }
    $docs | Add-Member ScriptMethod Add {
        if ($env:REAL_IMPORT -eq '1') { return $global:realWord.Documents.Add() }
        throw 'blank-document-error'
    }
    $app = [pscustomobject]@{Documents=$docs; Visible=$false; DisplayAlerts=0; AutomationSecurity=3}
    if ($env:REAL_IMPORT -eq '1') {
        $global:realWord = Microsoft.PowerShell.Utility\\New-Object -ComObject Word.Application
        $global:realWord.DisplayAlerts = 0
        $global:realWord.AutomationSecurity = 3
    }
    $app | Add-Member ScriptMethod Quit {
        if (-not $global:realWord) { throw 'quit-error' }
        try {
            $output = Join-Path $env:EXPORT_ROOT ([IO.Path]::ChangeExtension($env:INPUT_NAME, '.doc'))
            if (Test-Path $output) {
                $saved = $global:realWord.Documents.Open($output, $false, $true, $false)
                try {
                    [IO.File]::WriteAllText((Join-Path $env:EXPORT_ROOT 'doc-text.txt'), $saved.Content.Text)
                    if ($saved.Tables.Count -ne 2) { throw 'missing exported table' }
                    if ($env:INPUT_NAME -eq 'uart.v.md') {
                        if ($saved.TablesOfContents.Count -ne 0 -or $saved.Sections.Count -ne 1 -or
                            $saved.Sections.Item(1).Headers.Item(1).Range.Text -notmatch '源码说明') {
                            throw 'unexpected front matter on source document'
                        }
                    } else {
                        if ($saved.TablesOfContents.Count -ne 1 -or $saved.Sections.Count -ne 2 -or
                            $saved.TablesOfContents.Item(1).Range.Text -notmatch '接口') {
                            throw 'missing cover, TOC or section break'
                        }
                        if ($env:INPUT_NAME -eq 'manual.md' -and $saved.Content.Text -notmatch 'RTL 实现手册') {
                            throw 'wrong manual cover'
                        }
                    }
                    if ($saved.InlineShapes.Count -ne 1 -or $saved.InlineShapes.Item(1).Type -ne 3 -or
                        $saved.InlineShapes.Item(1).Range.ParagraphFormat.Alignment -ne 1) { throw 'waveform must be embedded and centered' }
                    $section = $saved.PageSetup
                    $bodyWidth = $section.PageWidth - $section.LeftMargin - $section.RightMargin
                    $columns = $saved.Tables.Item(2).Columns
                    $signal = $saved.Tables.Item(2).Cell(2, 1)
                    if ($signal.Range.ParagraphFormat.Alignment -ne 1 -or $signal.VerticalAlignment -ne 1 -or
                        $saved.Tables.Item(2).Cell(2, 2).Range.ParagraphFormat.Alignment -ne 1 -or
                        $saved.Tables.Item(2).Cell(2, 3).Range.ParagraphFormat.Alignment -ne 1 -or
                        $saved.Tables.Item(2).Cell(2, 4).Range.ParagraphFormat.Alignment -ne 0) {
                        throw 'unexpected signal table alignment'
                    }
                    $total = ($columns | Measure-Object -Property Width -Sum).Sum
                    if ($total -lt $bodyWidth * 0.95 -or $columns.Item(4).Width -lt $bodyWidth * 0.55) {
                        throw "collapsed table columns: $total / $bodyWidth"
                    }
                } finally { $saved.Close(0) }
            }
        } finally { $global:realWord.Quit() }
    }
    return $app
}
try {
    & $env:EXPORT_SCRIPT -Directory $env:EXPORT_ROOT -WordWorkerId ([guid]::NewGuid())
} catch {
    [Console]::Error.WriteLine($_.Exception.Message)
    exit 1
} finally {
    if ($global:locked) { $global:locked.Dispose() }
}
"""


@unittest.skipUnless(os.name == "nt" and shutil.which("pwsh"), "Windows PowerShell 7 required")
class WordHtmlImport(unittest.TestCase):
    def export(self, root, *, real_import=False, hide_markdown=False, extra="", name="spec.md"):
        (root / name).write_text("# UART 接收时序\n\n|周期|输出|\n|---|---|\n|155|有效|\n\n"
                                      "## 接口\n\n|信号名称|方向|位宽（bit）|功能说明与采样条件|\n|---|---|---|---|\n"
                                      "|i_rx|Input|1|先在时钟上升沿经两级同步再检测起始位|\n" + extra,
                                      encoding="utf-8")
        env = dict(os.environ, EXPORT_SCRIPT=str(EXPORT), EXPORT_ROOT=str(root), INPUT_NAME=name,
                   REAL_IMPORT=str(int(real_import)), HIDE_MARKDOWN=str(int(hide_markdown)))
        return subprocess.run(["pwsh", "-NoProfile", "-NonInteractive", "-Command", DRIVER],
                              capture_output=True, env=env, timeout=90)

    def test_missing_cmdlet_renders_heading_and_table_for_office(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run = self.export(root, hide_markdown=True)
            self.assertIn(b"open-event-error", run.stderr)
            html = (root / "observed.html").read_text(encoding="utf-8")
            self.assertRegex(html, r"<h1[^>]*>UART 接收时序</h1>")
            self.assertIn('<table align="center"', html)
            self.assertRegex(html, r'<td[^>]*border:[^>]+>155</td>')

    def test_spec_math_and_typography_are_scoped(self):
        extra = "\n$y = a \\times b + c$\n\n$$\np_1 = a \\times b\n$$\n\n```text\n// 共 2 级流水线\n    p ← a × b\n```\n"
        for name in ("spec.md", "mac_spec.md", "manual.md", "inspect.py.md", "notes.md"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                self.export(root, extra=extra, name=name)
                html = (root / "observed.html").read_text(encoding="utf8")
                if name == "notes.md":
                    self.assertIn("Calibri", html)
                    self.assertNotIn("Cambria Math", html)
                    continue
                self.assertIn('"Times New Roman","Microsoft YaHei"', html)
                self.assertIn("color:#000000", html)
                self.assertIn("y = a × b + c", html)
                self.assertIn("p<sub>1</sub> = a × b", html)
                self.assertNotIn("\\times", html)
                self.assertIn("// 共 2 级流水线", html)
                self.assertIn("    p ← a × b", html)

    def test_dense_phase_matrix_retains_actions_and_transitions(self):
        matrix = ("\n|状态|相位 0|相位 1|相位 2|相位 3|出口|\n"
                  "|---|---|---|---|---|---|\n"
                  "|ST_START|拉低时钟并保持数据直到采样结束|同左|释放时钟|产生起始条件|进入等待状态并置完成标志|\n")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.export(root, extra=matrix)
            html = (root / "observed.html").read_text(encoding="utf8")
            self.assertIn("<h4>状态：ST_START</h4>", html)
            self.assertIn("相位 0、相位 1</strong>：拉低时钟并保持数据直到采样结束", html)
            self.assertIn("出口</strong>：进入等待状态并置完成标志", html)
            self.assertNotIn("<th>相位 3</th>", html)
            self.assertIn("<colgroup>", html)

    def test_locked_html_does_not_hide_word_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run = self.export(root)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn(b"open-event-error", run.stderr)
            self.assertIn(b"blank-document-error", run.stderr)
            self.assertFalse((root / "spec.doc").exists())

    @unittest.skipUnless(os.environ.get("RVG_TEST_DESKTOP_WORD") == "1", "requires desktop Word")
    def test_manual_book_and_individual_word_documents(self):
        for name in ("manual.md", "uart.v.md"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                shutil.copyfile(ROOT_IMAGE, root / "hold.svg")
                run = self.export(root, real_import=True, extra="\n![hold](hold.svg)\n", name=name)
                self.assertEqual(run.returncode, 0, run.stderr.decode("utf-8", "replace"))
                self.assertTrue((root / name).with_suffix(".pdf").read_bytes().startswith(b"%PDF-"))
                text = (root / "doc-text.txt").read_text(encoding="utf8")
                self.assertEqual("RTL 实现手册" in text, name == "manual.md")

    @unittest.skipUnless(os.environ.get("RVG_TEST_DESKTOP_WORD") == "1", "requires desktop Word")
    def test_real_word_exports_after_open_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copyfile(ROOT_IMAGE, root / "hold.svg")
            run = self.export(root, real_import=True, extra="\n![hold](hold.svg)\n")
            self.assertEqual(run.returncode, 0, run.stderr.decode("utf-8", "replace"))
            self.assertEqual((root / "spec.doc").read_bytes()[:8], bytes.fromhex("D0CF11E0A1B11AE1"))
            self.assertTrue((root / "spec.pdf").read_bytes().startswith(b"%PDF-"))
            text = (root / "doc-text.txt").read_text(encoding="utf-8")
            self.assertIn("UART 接收时序", text)
            self.assertIn("155", text)
            self.assertNotIn("RVGPICTURE", text)
            self.assertFalse(list(root.glob(".render-*")))

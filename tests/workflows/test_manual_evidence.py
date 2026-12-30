"""Exercise manual publication with optional, explicitly isolated report fixtures."""
import json
import re
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from verilog_generator.manuals.delivery import compile_manuals, fingerprint, manual_audit
from verilog_generator.manuals.evidence import topics
from verilog_generator.workspaces.layout import workspace
from tests.workflows import test_workspace_delivery as workspace_tests


class ManualEvidence(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        workspace(self.root, initialize=True)
        self.inventory = ["rtl/gate.v"]
        self.source = self.root / self.inventory[0]
        self.source.write_text("module gate(input a,b,output y); assign y=a&b; endmodule")
        (self.root / "docs/rtl").mkdir(exist_ok=True)
        (self.root / "docs/rtl/gate.v.md").write_text(
            f"# rtl/gate.v\n<!-- source-sha256: {fingerprint(self.source)} -->\n"
            "## 职责与接口\ngate 的输入 a、b，输出 y。\n## 实现与时序\n按位与。\n"
            "## 边界与失败\n只处理二值。\n## 复现与验证\n遍历四种输入。", encoding="utf8")
        self.guide = workspace_tests.WorkspaceDelivery().design_guide(self.root, self.inventory)
        self.initial = self.guide.read_text(encoding="utf8")
        self.reports = self.root / "reports"

    def audit(self):
        return manual_audit(self.root, self.inventory)["design_manual"]

    def write(self, extra):
        digest = self.audit()["sha256"]
        text = re.sub("design-sha256: [a-f0-9]+", "design-sha256: " + digest, self.initial)
        self.guide.write_text(text.replace("## 设计约束与使用限制", extra + "\n## 设计约束与使用限制"), encoding="utf8")

    def test_no_evidence_creates_no_claims(self):
        self.assertEqual(self.audit()["issues"], [])
        candidates = self.audit()["evidence"]
        self.assertEqual(candidates["reports"], [])
        self.assertFalse(candidates["testbenches"])
        self.assertFalse(candidates["simulation"])

    def test_testbench_and_saved_simulation(self):
        self.inventory.append("tb/tb_gate.v")
        bench = self.root / self.inventory[-1]
        bench.write_text("module tb_gate; endmodule")
        self.assertIn("Testbench", str(self.audit()["issues"]))
        tb = "### Testbench 说明\ntb_gate 驱动输入组合，在信号稳定后检查输出。\n"
        self.write(tb)
        self.assertEqual(self.audit()["issues"], [])
        report = {"verified_sources": {f: fingerprint(self.root / f) for f in self.inventory},
                  "cycles": 4, "functional_verdict": "pass", "trace_matches": True,
                  "invocation": {"top":"tb_gate", "testbench": [self.inventory[-1]]},
                  "simulation": {"passed": True, "trace_rows":4, "self_check":{"pass_seen":True, "fail_seen":False}}}
        file = self.reports / "verification.json"
        file.write_text(json.dumps(report))
        self.assertIn("仿真结果", str(self.audit()["issues"]))
        self.write(tb + "### 仿真结果\n四种输入均通过，见 reports/verification.json。")
        check = self.audit()
        self.assertFalse(check["issues"])
        stage = self.root / "print"
        stage.mkdir()
        with patch("subprocess.run", side_effect=AssertionError("no tool rerun")):
            compile_manuals(self.root, stage, [], check["evidence"])
        md = (stage / "manual.md").read_text(encoding="utf8")
        self.assertIn("共运行 4 拍", md)
        self.assertNotIn("覆盖率", md)
        self.write(tb + "### 仿真结果\n四组均通过。\n## 附录\nreports/verification.json")
        self.assertEqual(self.audit()["issues"], [])
        report["simulation"]["trace_rows"] = 3
        file.write_text(json.dumps(report))
        self.assertIn("冲突", str(self.audit()["issues"]))
        bench.write_text("module tb_gate; wire sum; endmodule")
        self.assertIn("源码不匹配", str(self.audit()["issues"]))

    def test_zero_toggle_handoff_and_publication(self):
        report = self.reports / "code_coverage.json"
        data = {"coverage": {"code": {"toggle": {"covered": 0, "total": 18}}}}
        report.write_text(json.dumps(data))
        self.write("### 代码覆盖率\n翻转 0/18，待核查。见 reports/code_coverage.json。")
        check = self.audit()
        self.assertFalse(check["issues"])
        item = check["evidence"]["reports"][0]
        self.assertEqual(item["coverage_review"][0]["metric"], "coverage.code.toggle")
        self.assertEqual(item["coverage_review"][0]["reasons"], ["零命中"])
        self.assertFalse(check["evidence"]["simulation"])
        report.write_text(json.dumps({"coverage": {"code": {"branch": {"hit": 1, "total": 18}}}}))
        self.assertNotIn("coverage_review", self.audit()["evidence"]["reports"][0])

    def test_assertion_and_requirement_reports(self):
        data = {"coverage": {"assertion": {"hit": 0, "total": 2},
                             "requirements": {"hit": 12, "total": 10}}}
        (self.reports/"coverage.json").write_text(json.dumps(data))
        self.write("### 断言覆盖率\n0/2，待核查，见 reports/coverage.json。\n"
                   "### 需求覆盖率\n12/10，待核查，见 reports/coverage.json。")
        check = self.audit()
        self.assertFalse(check["issues"])
        report = check["evidence"]["reports"][0]
        self.assertEqual(len(report["coverage_review"]), 2)
        self.assertEqual(set(report["topics"]), {"断言覆盖率", "需求覆盖率"})

    def test_native_zero_is_reviewed_without_replacing_counts(self):
        report = self.reports / "logic.html"
        report.write_text("Xcrg Module Summary of gate Instance count 1 "
                          "Toggle Coverage Score Total Bits 14 0 0.00")
        self.write("### 代码覆盖率\n{{metrics:code|reports/logic.html}}\n## 附录\n复现入口。")
        check = self.audit()
        self.assertFalse(check["issues"])
        self.assertEqual(check["evidence"]["reports"][0]["coverage_review"][0]["total"], 14)
        for explanation in ("现有资料不足，翻转待核查。", "全部统计位在采样窗口内保持恒定，实际未翻转。",
                            "同次运行的波形显示统计范围内有反向变化，统计异常。"):
            self.write(f"### 代码覆盖率\n{{{{metrics:code|reports/logic.html}}}}\n{explanation}\n## 附录\n复现入口。")
            with patch("subprocess.run", side_effect=AssertionError("no rerun")):
                compile_manuals(self.root, self.root, [], self.audit()["evidence"])
            text = (self.root / "manual.md").read_text(encoding="utf8")
            self.assertIn("| 翻转 | 0 | 14 | 0.00% |", text)
            self.assertIn(explanation, text)
            self.assertIn("同次运行", text)

    def test_stage_and_coverage_report_contract(self):
        paths = {
            "reports/functional_coverage.txt": ("功能覆盖率", "命中 4/5 个 bin"),
            "reports/code_coverage.txt": ("代码覆盖率", "语句 80%"),
            "reports/verification_coverage.csv": ("验证覆盖率", "需求 2/3"),
            "prj/core.runs/synth_1/gate_utilization_synth.rpt": ("综合资源", "LUT 16"),
            "prj/core.runs/impl_1/gate_utilization_placed.rpt": ("实现资源", "LUT 17"),
            "reports/synth_timing.rpt": ("综合时序分析", "WNS 0.2 ns"),
            "reports/timing_summary_routed.rpt": ("实现时序分析", "WNS -0.2 ns，未满足"),
        }
        chapters = []
        for name, (label, value) in paths.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(value, encoding="utf8")
            chapters.append(f"### {label}\n{value}，见 `{name}`。\n")
        check = self.audit()
        self.assertEqual({r["path"]:r["topics"] for r in check["evidence"]["reports"]},
                         {k:[v[0]] for k,v in paths.items()})
        for name in paths:
            self.assertIn(name, str(check["issues"]))
        self.write("\n".join(chapters))
        self.assertFalse(self.audit()["issues"])
        (self.root / "reports/timing_summary_routed.rpt").write_text("WNS -0.1 ns")
        self.assertNotEqual(check["sha256"], self.audit()["sha256"])

    def test_no_silent_attribution_or_stale_result(self):
        file = self.reports / "utilization_synth.rpt"
        file.write_text("resource utilization for another top")
        self.write("<!-- report-excluded: reports/utilization_synth.rpt | 另一顶层的记录 -->")
        self.assertFalse(self.audit()["issues"])
        data = {"stage":"post-route", "verified_sources":{"rtl/gate.v":"0"*64}, "timing":{"wns":-1}}
        (self.reports / "sta.json").write_text(json.dumps(data))
        self.assertIn("源码不匹配", str(self.audit()["issues"]))
        self.assertIn("实现时序分析", str(self.audit()["evidence"]["reports"]))

    def test_failure_is_not_promoted_to_a_pass(self):
        path = self.reports / "verification.json"
        failure = {"functional_verdict": "fail", "trace_matches": False, "cycles": 2,
                   "verified_sources": {"rtl/gate.v": fingerprint(self.source)}}
        path.write_text(json.dumps(failure))
        self.write("### 仿真结果\n通过，见 reports/verification.json。")
        self.assertIn("实际仿真结果", str(self.audit()["issues"]))
        self.write("### 仿真结果\n第 2 拍失配，仿真失败。见 reports/verification.json。")
        check = self.audit()
        self.assertFalse(check["issues"])
        stage = self.root / "print"
        stage.mkdir()
        compile_manuals(self.root, stage, [], check["evidence"])
        content = (stage / "manual.md").read_text(encoding="utf8")
        self.assertIn("功能仿真失败", content)
        self.assertNotIn("功能仿真通过", content)

    def test_failed_or_ambiguous_binding(self):
        path = self.reports / "verification.json"
        path.write_text("{broken", encoding="utf8")
        self.assertIn("无法读取", str(self.audit()["issues"]))
        data = {"functional_verdict":"pass", "verified_sources":{"rtl/gate.v":fingerprint(self.source)},
                "trace_matches":True, "simulation":{"stages":[{"returncode":1}]}}
        path.write_text(json.dumps(data))
        self.assertIn("冲突", str(self.audit()["issues"]))
        data.update(simulation={}, golden="missing.json", golden_sha256="1"*64)
        path.write_text(json.dumps(data))
        self.assertIn("golden 缺失", str(self.audit()["issues"]))

    def test_report_change_during_publication(self):
        from verilog_generator.manuals.delivery import publish
        import subprocess
        source = self.reports / "timing_summary_routed.rpt"
        source.write_text("WNS -0.1 ns")
        self.write("### 实现时序分析\n见 reports/timing_summary_routed.rpt，WNS -0.1 ns。")
        spec = self.root / "docs/approved.md"
        spec.write_text("# Gate")

        def conversion(argv, **kwargs):
            stage = Path(argv[argv.index("-Directory") + 1] if "-Directory" in argv else argv[-1])
            for f in stage.rglob("*.md"):
                f.with_suffix(".pdf").write_bytes(b"%PDF-")
                f.with_suffix(".doc").write_bytes(bytes.fromhex("D0CF11E0A1B11AE1"))
            source.write_text("WNS 0.0 ns")
            return subprocess.CompletedProcess(argv,0,b"",b"")

        with patch("shutil.which", return_value="renderer"), patch("subprocess.run", side_effect=conversion):
            with self.assertRaisesRegex(ValueError, "报告已变化"):
                publish(self.root, [spec], self.inventory)
        self.assertFalse(list((self.root/"docs/release").iterdir()))

    def test_combined_report_distinguishes_stages(self):
        labels=topics("reports/result.json", {"synthesis":{"resources":{"LUT":1},"timing":{"wns":1}},
                                              "implementation":{"utilization":{"LUT":2},"timing":{"wns":-1}},
                                              "coverage":{"functional":0.6,"code":0.7}})
        self.assertEqual(labels, {"综合资源","实现资源","综合时序分析","实现时序分析","功能覆盖率","代码覆盖率"})

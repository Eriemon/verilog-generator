"""Isolated report fragments for checking formats and rejection rules, never design data."""
from pathlib import Path
import tempfile
import unittest

from verilog_generator.manuals.metrics import comparison, expand_metrics, read_metrics, register_setup, coverage_review


class ReportMetrics(unittest.TestCase):
    command = "report_timing -from [all_registers] -to [all_registers] -delay_type max -max_paths 1"
    path = """Slack (MET) : 2.000ns
Source: counter[0]/C
(rising edge-triggered cell FDRE clocked by core  {rise@0.000ns fall@5.000ns period=10.000ns})
Destination: bank/EN
(rising edge-triggered cell RAMB18E1 clocked by core  {rise@0.000ns fall@5.000ns period=10.000ns})
Path Type: Setup (Max at Slow Process Corner)
Requirement: 10.000ns"""

    def read(self, text):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"example.rpt"
            path.write_text(text, encoding="utf8")
            return read_metrics(path)

    def test_reject_io_hold_cross_clock_and_multicycle(self):
        for invalid in (self.path.replace("cell FDRE", "port"), self.path.replace("Setup", "Hold"),
                        self.path.replace("by core", "by slow", 1), self.path.replace("Requirement: 10", "Requirement: 20"),
                        self.path.replace("2.000ns", "10.000ns")):
            self.assertFalse(register_setup(invalid, self.command))
        self.assertFalse(register_setup(self.path, self.command+" -through delay"))

    def test_estimate_uses_register_setup_never_global_slack(self):
        prefix = """| Tool Version : Vivado 2025.1
| Design State : Routed
| Design : counter
| Device : 7a35t-cpg236
| Speed File : -1
| Command : """
        checks = ("no_clock","unconstrained_internal_endpoints","no_input_delay","no_output_delay",
                  "partial_input_delay","partial_output_delay","multiple_clock")
        summary = self.read(prefix+"""report_timing_summary -delay_type min_max
WNS(ns) TNS(ns) Count Total WHS(ns)
--- ---- ---
0.200 0.000 0 4 -0.005 -0.005 1 4
core {0.000 5.000} 10.000 100.000
"""+"".join(f"checking {key} (0)\n" for key in checks))
        setup = self.read(prefix+self.command+"\n"+self.path)
        text = comparison("timing", [summary, setup])
        self.assertIn("125.00", text)
        self.assertIn("存在违例", text)
        self.assertIn("未估算", comparison("timing", [summary]))
        summary["checks"]["no_input_delay"] = "2"
        self.assertIn("未估算", comparison("timing", [summary,setup]))
        summary["checks"]["no_input_delay"] = "0"
        with self.assertRaisesRegex(ValueError, "时钟"):
            comparison("timing", [summary, dict(setup, period="12.000")])
        with self.assertRaisesRegex(ValueError, "周期"):
            comparison("timing", [summary, dict(summary, stage="综合后", clocks=[("core", "12.000")])])
        summary["clocks"].append(("pixel", "20.000"))
        self.assertIn("未估算", comparison("timing", [summary,setup]))

    def test_resource_units_stage_and_binding(self):
        report = self.read("""| Tool Version : Vivado 2025.1
| Design State : Routed
| Design : bank
| Device : xc7a35tcpg236-1
| Speed File : -1
| Command : report_utilization -file sample
| Block RAM Tile | 0.5 | 0 | 0 | 50 | 1.00 |
| Bonded IOB | 2 | 0 | 0 | 100 | 2.00 |
| DSPs | 0 | 0 | 0 | 90 | 0.00 |
""")
        text = comparison("resources", [report])
        for word in ("N/A", "未报告", "0.5", "36 Kb", "0.00%"):
            self.assertIn(word, text)
        self.assertNotIn("IOBs", text)
        self.assertIn("IOBs", comparison("io", [report]))
        for change in ({}, {"device":"another"}, {"top":"other"}):
            with self.assertRaises(ValueError):
                comparison("resources", [report,dict(report,**change)])

    def test_explicit_selection_and_appendix(self):
        record = {"path":"reports/dut.html","metrics":self.read(
            "Xcrg Module Summary of core Instance count 1 Statement Coverage Summary for Module : core "
            "Statement Coverage Score 8 4 3 1 75"),"conflicts":[]}
        evidence = {"reports":[record]}
        marker = "{{metrics:code|reports/dut.html}}"
        with self.assertRaises(ValueError):
            expand_metrics(marker,evidence)
        text, paths = expand_metrics(marker+"\n## 附录",evidence)
        self.assertIn("75%",text)
        self.assertEqual(paths,{"reports/dut.html"})
        self.assertIn("reports/dut.html",text.split("## 附录")[1])
        record["conflicts"].append("wrong revision")
        with self.assertRaises(ValueError):
            expand_metrics(marker+"\n## 附录", evidence)

    def test_review_all_counts_and_keep_raw_rows(self):
        for kind in ("code", "functional"):
            for label in ("翻转", "line", "state", "branch", "cross", "event"):
                rows = [[label, "0", "26", "0.00%"], ["next", "3", "2", "150%"]]
                report = {"kind": kind, "rows": rows}
                findings = coverage_review(report)
                self.assertEqual([f["metric"] for f in findings], [label, "next"])
                self.assertIn("零命中", findings[0]["reasons"])
                self.assertIn("命中数超过总数", findings[1]["reasons"])
                self.assertIn("百分比越界", findings[1]["reasons"])
                text = comparison(kind, [report])
                self.assertIn("| 0 | 26 | 0.00% |", text)
                self.assertIn("同次运行", text)
                self.assertNotIn("统计异常", text)
                self.assertEqual(rows[1], ["next", "3", "2", "150%"])

    def test_structured_reports_across_scopes(self):
        counts = {"hit": 0, "total": 8}
        for data in ({"toggle_coverage": counts}, {"code_coverage": {"toggle": counts}},
                     {"simulation": {"coverage": {"code": {"toggle": counts}}}},
                     {"coverage": {"functional": {"toggle": counts}}},
                     {"assertion_coverage": counts}, {"requirements_coverage": counts}):
            result = coverage_review({}, data)
            self.assertEqual(len(result), 1)
            self.assertEqual(result[0]["reasons"], ["零命中"])
            self.assertEqual(result[0]["total"], 8)
        self.assertFalse(coverage_review({}, {"unrelated": counts}))
        self.assertFalse(coverage_review({}, {"coverage": {"collected": False}}))

    def test_known_ratio_only_and_display_precision(self):
        for score in ("33.33%", "33.3%", 33):
            item = {"covered": 1, "total": 3, "percent": score, "method": "ratio"}
            self.assertEqual(coverage_review({}, {"coverage": item}), [])
        item.update(percent=75, total=4, covered=2)
        self.assertIn("比例与计数不符", coverage_review({}, {"coverage": item})[0]["reasons"])
        for mode in ("weighted", "unknown"):
            item.update(method=mode)
            self.assertFalse(coverage_review({}, {"coverage": item}))
        self.assertFalse(coverage_review({"kind":"code", "rows":[["bit", "1", "100000", "0%"]]}))

    def test_incomplete_uncollected_and_inconsistent_values(self):
        cases = [
            ({"covered": 0}, "计数缺失"),
            ({"covered": 1, "total": 0}, "分母为零"),
            ({"covered": False, "total": 1}, "计数无效"),
            ({"covered": -1, "total": 4}, "计数无效"),
            ({"percent": "NaN"}, "百分比无效"),
            ({"percent": -1}, "百分比越界"),
            ({"percent": "105%"}, "百分比越界"),
            ({"covered": 0, "total": 18, "collected": False}, "未采集却有数值"),
            ({"hit": 2, "total": 6, "uncovered": 3}, "明细与总数不符"),
        ]
        for item, reason in cases:
            with self.subTest(item=item):
                result = coverage_review({}, {"coverage": {"branch": item}})
                self.assertIn(reason, result[0]["reasons"])
                self.assertNotIn("零命中", result[0]["reasons"])
        data = {"coverage": {"collected": False, "code": {"line": {"hit": 0, "total": 3}}}}
        self.assertEqual(coverage_review({}, data)[0]["reasons"], ["未采集却有数值"])

    def test_keep_inconsistent_native_counts_for_review(self):
        parsed = self.read("Xcrg Module Summary of core Instance count 1 Branch Coverage Summary for Module : core "
                           "Branch Coverage Score 8 7 4 87.50")
        self.assertIn("明细与总数不符", coverage_review(parsed)[0]["reasons"])
        self.assertIn("| 分支 | 7 | 8 | 87.50% |", comparison("code", [parsed]))

    def test_group_count_and_score_remain_distinct(self):
        result = self.read("Xcrg Category Expected Uncovered Covered Avg Percent 2 Variables 5 2 3 75 "
                           "Summary of Cover Point - op Category Expected Uncovered Covered Percent User Defined Bins 4 2 2 50 "
                           "Summary of Cover Point - reset Category Expected Uncovered Covered Percent User Defined Bins 1 0 1 100")
        self.assertEqual(result["score"],"75")
        self.assertEqual(coverage_review(result), [])
        result["summary"].update(hit="4", uncovered="1")
        self.assertIn("分组与明细不符", coverage_review(result)[0]["reasons"])
        self.assertIn("| op | 2 | 4 | 50% |",comparison("functional",[result]))

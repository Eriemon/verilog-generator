"""从新编写的规格、参考向量与自检输入验证正式输出。"""
import json
import shutil
from xml.etree import ElementTree
from pathlib import Path
import tempfile
import unittest

from verilog_generator.workflows.full import deliver
from verilog_generator.specs.specification import diagram_wave, load_spec, wave_from_samples, write_specs, write_wave


class FullWorkflow(unittest.TestCase):
    def test_trace_validity_requires_a_matching_known_guard(self):
        from verilog_generator.workflows.full import first_mismatch
        ports = [{"name": "empty", "width": 1, "direction": "output"},
                 {"name": "data", "direction": "output", "valid_when": {"port": "empty", "equals": 0}}]
        module = {}
        def compare(empty, observed, data, want=13):
            expected = {"case": "read", "cycle": 2, "outputs": {"empty": empty, "data": want}}
            actual = {"case": "read", "cycle": 2, "outputs": {"empty": observed, "data": data}}
            sim = {"stages": [{"stdout": "RVG_TRACE " + json.dumps(actual)}]}
            return first_mismatch(sim, [expected], (module, ports))
        self.assertIsNone(compare(1, 1, None))
        self.assertIsNone(compare(1, 1, "x"))
        self.assertIsNone(compare(0, 0, 13))
        self.assertEqual(compare(0, 0, "x")["port"], "data")
        self.assertEqual(compare(1, "x", 13)["port"], "empty")
        self.assertIsNotNone(compare(0, 1, None))
        module["model_cases"] = [{"id": "read", "checks": [{"cycle": 2, "outputs": {"data": 13}}]}]
        self.assertIsNotNone(compare(1, 1, None))

    def test_spec_reports_both_value_errors_and_validates_short_bound_wave(self):
        from verilog_generator.specs.specification import draft_issues, load_spec
        example = Path(__file__).resolve().parents[2] / "skills/readable-verilog-spec/references/capture-spec.json"
        document = json.loads(example.read_bytes())
        block = document["implementation"][0]
        original_kind = block["kind"]
        block["kind"] = "structural"
        diagram = document["timing_diagrams"][0]
        diagram["samples"] = diagram["samples"][1:]
        issues = draft_issues(document)
        self.assertTrue(any("implementation[0].kind" in i["paths"] and "sequential" in i["fact"] for i in issues))
        self.assertTrue(any("samples=2" in i["fact"] and "inputs=3" in i["fact"] for i in issues))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "spec.json")
            path.write_text(json.dumps(document))
            with self.assertRaisesRegex(ValueError, r"(?s)implementation\[0\].kind.*timing_diagrams\[0\].samples"):
                load_spec(path)
            block["kind"] = original_kind
            diagram["start_cycle"] = 1
            path.write_text(json.dumps(document))
            self.assertTrue(load_spec(path))
            diagram["samples"][0]["q"] = 0
            path.write_text(json.dumps(document))
            with self.assertRaisesRegex(ValueError, "第 1 拍 q"):
                load_spec(path)
    def test_scalar_holds_keep_sample_times_and_real_pulses(self):
        original = {"signal": [["I2S", {"name": "ws", "wave": "00.|00", "node": "a....b", "phase": 0.5},
                                {"name": "sd", "wave": "0010110", "period": 2}],
                               {"name": "clk", "wave": "pPnN"}, {"name": "data", "wave": "==xxzz", "data": ["0", "0"]}],
                    "edge": ["a~>b"]}
        snapshot = json.dumps(original)
        wave = diagram_wave({"id": "timing", "wavejson": original}, [])
        group = wave["signal"][0]
        self.assertEqual(group[1], {**original["signal"][0][1], "wave": "0..|.."})
        self.assertEqual(group[2], {**original["signal"][0][2], "wave": "0.101.0"})
        self.assertEqual(wave["signal"][1:], original["signal"][1:])
        self.assertEqual(wave["edge"], original["edge"])
        self.assertEqual(json.dumps(original), snapshot)
        samples = [{"ws": v} for v in [0, "0", 1, "1", 0]]
        self.assertEqual(wave_from_samples(samples, [{"name": "ws", "width": 1}])["signal"][0]["wave"], "0.1.0")

    @unittest.skipUnless(shutil.which("wavedrom"), "需要实际 WaveDrom CLI")
    def test_i2s_svg_draws_flat_holds_and_preserves_edges(self):
        lanes = {"bclk": "01100110", "ws": "00000000", "sd": "11100000", "pulse": "00100"}
        diagram = {"id": "bclk_phase", "wavejson": {"signal": [{"name": k, "wave": v} for k, v in lanes.items()]}}
        wave = diagram_wave(diagram, [])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_wave(root, "i2s_tx", "bclk_phase", wave, [], [])
            svg = ElementTree.parse(root / "i2s_tx/waveforms/bclk_phase.svg")
            for i, (name, values) in enumerate(lanes.items()):
                group = svg.find(f".//*[@id='wavelane_draw_{i}_0']")
                self.assertIsNotNone(group, name)
                segments = [use.get("{http://www.w3.org/1999/xlink}href", use.get("href")) for use in group]
                self.assertNotIn("#0m0", segments)
                self.assertNotIn("#1m1", segments)
                self.assertEqual(segments.count("#0m1"), values.count("01"))
                self.assertEqual(segments.count("#1m0"), values.count("10"))
                if name == "ws":
                    self.assertEqual(set(segments), {"#000"})

    def test_examples_link_input_combinations_to_visible_results(self):
        example = Path(__file__).resolve().parents[2] / "skills/readable-verilog-spec/references/capture-spec.json"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_specs(load_spec(example), root)
            md = (root/"capture/capture_spec.md").read_text(encoding="utf-8")
            self.assertEqual(md.count("**读图与效果**"), 3)
            self.assertIn("冲突沿后 q=0", md)
            self.assertIn('<div align="center">', md)
            self.assertIn("|:---:|", md)
            self.assertNotIn("| 采样点 |", md)
            self.assertNotIn('```wavedrom', md)
            self.assertNotIn("| 时钟域 | 触发/更新 |", md)
            doc = json.loads(example.read_text(encoding="utf-8"))
            doc["timing_diagrams"][2]["samples"][2]["q"] = 255
            invalid = root/"invalid.json"
            invalid.write_text(json.dumps(doc))
            with self.assertRaisesRegex(ValueError, "第 2 拍 q"):
                load_spec(invalid)

    def test_unlinked_case_shows_sparse_expectations_at_labelled_cycles(self):
        example = Path(__file__).resolve().parents[2] / "skills/readable-verilog-spec/references/capture-spec.json"
        modules = load_spec(example)
        case = {"id": "late", "inputs": [{"en": 0}] * 40 + [{"en": 1}],
                "parameters": {"W": 8}, "checks": [{"cycle": 40, "outputs": {"q": 90}}]}
        modules["capture"][0]["model_cases"].append(case)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_specs(modules, root)
            md = (root / "capture/capture_spec.md").read_text(encoding="utf-8")
            self.assertIn("第 40 拍", md)
            self.assertIn("q=90", md)
            self.assertNotIn("| 周期 | 输入激励", md)
            chart = json.loads((root / "capture/waveforms/cases/late-1.json").read_text())
            self.assertEqual(chart["signal"][0]["data"], ["0", "40"])
    def test_dense_case_uses_one_captioned_window_and_keeps_all_evidence(self):
        root_spec = Path(__file__).resolve().parents[2] / "skills/readable-verilog-spec/references/capture-spec.json"
        modules = load_spec(root_spec)
        case = {"id": "dense_event", "illustrate_cycle": 30, "description": "检查稳定输入条件下的返回值。",
                "effect": "这一拍返回更新后的数据。",
                "inputs": [{f"in{k}": (i + k) % 2 for k in range(9)} for i in range(64)],
                "checks": [{"cycle": i, "outputs": {"q": i}} for i in range(0, 64, 2)]}
        modules["capture"][0]["model_cases"].append(case)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_specs(modules, root)
            folder = root / "capture"
            charts = list((folder / "waveforms/cases").glob("dense_event-*.json"))
            self.assertEqual(len(charts), 1)
            lanes = json.loads(charts[0].read_bytes())["signal"]
            self.assertIn("30", lanes[0]["data"])
            self.assertLessEqual(len(lanes[0]["data"]), 6)
            self.assertLessEqual(len(lanes), 7)
            self.assertEqual(json.loads((folder / "model_cases/dense_event.json").read_bytes()), case)
            md = (folder / "capture_spec.md").read_text(encoding="utf8")
            self.assertIn("第 30 拍应观察到 `q=30`", md)
            self.assertIn(case["effect"], md)
            self.assertIn("model_cases/dense_event.json", md)

    def test_compare_actual_trace(self):
        with tempfile.TemporaryDirectory() as base:
            root = Path(base)
            rtl, tb, spec, expected = [root / name for name in ("mux.v", "witness.v", "spec.json", "expected.json")]
            rtl.write_text("module choose(input a,b,sel,output y);assign y=sel?b:a;endmodule")
            tb.write_text('module witness;reg a,b,s;wire y;choose dut(a,b,s,y);initial begin a=0;b=1;s=0;'
                          '#1;$display("RVG_TRACE %0d",y);s=1;#1;$display("RVG_TRACE %0d",y);$finish;end endmodule')
            spec.write_text(json.dumps({"name": "choose", "ports": [
                {"name": name, "direction": "output" if name == "y" else "input"} for name in ("a", "b", "sel", "y")],
                "timing_diagrams": [{"id": "toggle", "wavejson": {"signal": [{"name": "sel", "wave": "01"}]}}]}))
            expected.write_text("[0,1]")
            result = deliver(spec, root / "good", [rtl], [tb], "witness", expected)
            self.assertTrue(result["passed"], result)
            self.assertTrue((root / "good/choose/choose_spec.md").is_file())
            expected.write_text("[1,1]")
            self.assertFalse(deliver(spec, root / "bad", [rtl], [tb], "witness", expected)["passed"])

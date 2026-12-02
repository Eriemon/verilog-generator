"""从新编写的规格、参考向量与自检输入验证正式输出。"""
import json
from pathlib import Path
import tempfile
import unittest

from verilog_generator.workflows.full import deliver
from verilog_generator.specs.specification import load_spec, write_specs


class FullWorkflow(unittest.TestCase):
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

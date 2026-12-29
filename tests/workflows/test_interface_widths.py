"""确认用的默认配置与 RTL 实际特化使用相同的位数表达式。"""
from pathlib import Path
import json
import tempfile
import unittest

from verilog_generator.specs.specification import draft_issues, interface_summary, load_spec, port_width
from verilog_generator.dispatch import dispatch
from verilog_generator.models.golden import digest
from verilog_generator.workflows.full import check_ports


class InterfaceWidths(unittest.TestCase):
    def test_expression_string_and_real_defaults(self):
        ports = [{"name": "y", "direction": "output", "width": 1}]
        with tempfile.TemporaryDirectory() as tmp:
            rtl = Path(tmp, "dut.v")
            for value, good, bad in (("~1'b1", "1'b0", "1'b1"), ('"BRAM"', '"BRAM"', '"LUTRAM"'),
                                     ("1.5", "1.5", "2.5")):
                with self.subTest(value=value):
                    modules = {"dut": ({"parameters": [{"name": "C_MODE", "default": value}]}, ports)}
                    definition = "module dut #(parameter C_MODE={})(output y); assign y=0; endmodule"
                    rtl.write_text(definition.format(good))
                    check_ports(modules, [rtl], [])
                    rtl.write_text(definition.format(bad))
                    with self.assertRaisesRegex(ValueError, "C_MODE"):
                        check_ports(modules, [rtl], [])

    def test_non_width_parameter_default_even_with_parent_override(self):
        with tempfile.TemporaryDirectory() as tmp:
            rtl = Path(tmp, "polarity.v")
            for default in (1, "1'b1"):
                modules = {"dut": ({"parameters": [{"name": "C_INVERT", "default": default}]},
                                   [{"name": "y", "direction": "output", "width": 1}])}
                for parent in ("", "module top; dut #(.C_INVERT(1)) u(); endmodule"):
                    with self.subTest(default=default, parent=parent):
                        src = "module dut #(parameter C_INVERT=1'b1)(output y); assign y=C_INVERT; endmodule\n"
                        rtl.write_text(src + parent)
                        check_ports(modules, [rtl], [])
                        rtl.write_text(src.replace("1'b1", "1'b0") + parent)
                        with self.assertRaisesRegex(ValueError, "C_INVERT"):
                            check_ports(modules, [rtl], [])

    def test_dispatch_normalizes_new_draft_before_review(self):
        example = Path(__file__).resolve().parents[2] / "skills/readable-verilog-spec/references/capture-spec.json"
        doc = json.loads(example.read_text(encoding="utf8").replace("C_WIDTH", "DATA_W"))
        doc["parameters"].append(dict(doc["parameters"][0], name="STRB_W", default="DATA_W/8"))
        doc["model_cases"][0]["parameters"] = {"DATA_W": 8}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            spec = root / "spec.json"
            spec.write_bytes(json.dumps(doc, indent=2).replace("\n", "\r\n").encode("utf-8-sig"))
            old = digest(spec)
            result = dispatch(root, goal="设计一个可配置寄存器")
            self.assertEqual(result["status"], "await_confirmation")
            self.assertEqual(result["parameter_renames"][0]["renamed"], {"DATA_W": "C_DATA_W", "STRB_W": "C_STRB_W"})
            self.assertEqual(result["revision"], digest(spec))
            self.assertNotEqual(result["revision"], old)
            fixed = json.loads(spec.read_bytes())
            self.assertEqual(fixed["parameters"][1]["default"], "C_DATA_W/8")
            self.assertEqual(fixed["model_cases"][0]["parameters"], {"C_DATA_W": 8})
            self.assertIn("C_DATA_W", [p["width"] for p in fixed["ports"]])
            self.assertIn("C_STRB_W", Path(result["spec_files"][0]).read_text(encoding="utf8"))
            self.assertTrue(spec.read_bytes().startswith(b"\xef\xbb\xbf"))
            self.assertIn(b"\r\n", spec.read_bytes())
            self.assertNotIn("parameter_renames", dispatch(root))
            with self.assertRaises(ValueError):
                dispatch(root, confirm=old)

    def test_normalization_respects_scopes_tokens_and_collisions(self):
        from verilog_generator.specs.parameter_names import normalize_draft
        top = {"name": "parent", "parameters": [{"name": "W", "default": 32}, {"name":"h", "default":"32'hFE"}],
               "ports": [{"name": "data", "width": "$clog2(W)"}], "description": '取W位；0..W-1；.W(W) "W" W_EXT'}
        child = {"name": "child", "parameters": [{"name": "W", "default": 8}, {"name": "C_W", "default": 4}]}
        case = {"id":"W", "parameters":{"W":4}, "inputs":[{"W":1}]}
        doc = {"modules":[top,child], "model_top":"parent", "model_cases":[case]}
        with tempfile.TemporaryDirectory() as tmp:
            spec = Path(tmp)/"spec.json"
            for cause in ("duplicate", "override", "port"):
                if cause == "override":
                    child["parameters"] = []
                    case["parameters"]["C_W"] = 8
                elif cause == "port":
                    del case["parameters"]["C_W"]
                    top["ports"].append({"name":"C_W","width":1})
                spec.write_text(json.dumps(doc))
                before = spec.read_bytes()
                with self.assertRaises(ValueError):
                    normalize_draft(spec)
                self.assertEqual(spec.read_bytes(), before)
            top["ports"].pop()
            child["ports"] = [{"name": "W", "width": 1}]
            spec.write_text(json.dumps(doc))
            normalize_draft(spec)
            fixed = json.loads(spec.read_bytes())
            parent, child = fixed["modules"]
            self.assertEqual(parent["ports"][0]["width"], "$clog2(C_W)")
            self.assertEqual(parent["parameters"][1]["default"], "32'hFE")
            self.assertEqual(parent["description"], '取C_W位；0..C_W-1；.W(C_W) "W" W_EXT')
            self.assertEqual(child["ports"][0]["name"], "W")
            self.assertEqual(fixed["model_cases"][0], {**case,"parameters":{"C_W":4}})

    def test_config_names_block_review_and_stale_confirmation(self):
        example = Path(__file__).resolve().parents[2] / "skills/readable-verilog-spec/references/capture-spec.json"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            spec = root / "spec.json"
            doc = json.loads(example.read_bytes())
            original = doc["parameters"][0]
            doc["parameters"] += [dict(original, name=n) for n in ("MST_N", "C_data_w", "C_")]
            spec.write_text(json.dumps(doc))
            result = dispatch(root, goal="设计 AXI 互连")
            self.assertEqual(result["status"], "draft")
            self.assertIn("'C_'", result["problem"])
            self.assertIn("C_MST_N", result["draft_issues"][0]["fact"])
            self.assertIn("C_DATA_W", result["draft_issues"][1]["fact"])
            self.assertEqual([i["paths"][0] for i in result["draft_issues"] if "C_XXXX" in i["fact"]],
                             [f"parameters[{i}].name" for i in (1, 2, 3)])
            state = root / ".readable-verilog/state.json"
            state.write_text(json.dumps({"confirmed": digest(spec), "objective": "设计 AXI 互连"}))
            self.assertEqual(dispatch(root, confirm=digest(spec))["status"], "draft")
            self.assertNotIn("confirmed", json.loads(state.read_bytes()))
            del doc["schema"]
            spec.write_text(json.dumps(doc))
            with self.assertRaisesRegex(ValueError, "C_MST_N"):
                load_spec(spec)
            doc["parameters"] = [original]
            doc["model_cases"][0]["parameters"] = {"WIDTH": 8}
            spec.write_text(json.dumps(doc))
            with self.assertRaisesRegex(ValueError, r"model_cases\[0\].parameters.WIDTH"):
                load_spec(spec)
            doc["model_cases"][0]["parameters"] = {"C_WIDTH": 8}
            spec.write_text(json.dumps(doc))
            self.assertEqual(dispatch(root)["status"], "await_confirmation")
            multi = {"modules": [{"name": "m", "parameters": [{"name": "SLV0_BASE"}]}]}
            self.assertIn("modules[0].parameters[0].name", draft_issues(multi)[0]["paths"])

    def test_default_and_derived_values(self):
        self.assertEqual(port_width("C_W/8", {"C_W": 64}, "strobes"), 8)
        self.assertEqual(port_width("$clog2(C_LANES)", {"C_LANES": "C_W/8", "C_W": 32}, "index"), 2)
        for width, params in [("按配置", {}), ("MISSING", {}), ("C_W", {"C_W":"C_W"}),
                              ("C_W / 8", {"C_W":4}), ("8/0", {}), (-1, {})]:
            with self.subTest(width=width), self.assertRaises(ValueError):
                port_width(width, params, "pin")
        proposed = interface_summary({"endpoint": ({"parameters":[]}, [{"name":"pin","width":"UNDECIDED"}])})
        self.assertIsNone(proposed[0]["ports"][0]["default_bits"])
        self.assertIn("UNDECIDED", proposed[0]["ports"][0]["width_issue"])

    def test_actual_override_and_default_mismatch(self):
        ports = [{"name":"data","direction":"input","width":"C_W"},
                 {"name":"mask","direction":"output","width":"C_W/8"}]
        modules = {"endpoint": ({"parameters":[{"name":"C_W","default":32}]}, ports)}
        self.assertEqual([p["default_bits"] for p in interface_summary(modules)[0]["ports"]], [32,4])
        with tempfile.TemporaryDirectory() as tmp:
            rtl = Path(tmp,"design.v")
            definition = ("module endpoint #(parameter C_W=32)(input [C_W-1:0] data, "
                          "output [C_W/8-1:0] mask); assign mask=0; endmodule\n")
            parent = "module top; endpoint #(.C_W(64)) u(); endmodule"
            rtl.write_text(definition + parent)
            check_ports(modules,[rtl],[])
            rtl.write_text(definition.replace("C_W/8-1", "3") + parent)
            with self.assertRaisesRegex(ValueError, "期望 8 位"):
                check_ports(modules,[rtl],[])
            rtl.write_text(definition.replace("C_W=32","C_W=64"))
            with self.assertRaisesRegex(ValueError, "默认值"):
                check_ports(modules,[rtl],[])

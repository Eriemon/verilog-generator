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
    def test_all_case_values_checked_before_review(self):
        template = Path(__file__).resolve().parents[2] / "skills/readable-verilog-spec/references/capture-spec.json"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "spec.json")
            for key, value in (("en", "7"), ("d", "256"), ("d", 1.5), ("d", None), ("d", {"raw": 1}),
                               ("q", 999), ("q", None)):
                with self.subTest(key=key, value=value):
                    doc = json.loads(template.read_bytes())
                    doc["timing_diagrams"] = doc["timing_diagrams"][:1]
                    case = doc["model_cases"][-1]
                    row = case["checks"][-1]["outputs"] if key == "q" else case["inputs"][-1]
                    row[key] = value
                    path.write_text(json.dumps(doc))
                    with self.assertRaisesRegex(ValueError, key):
                        load_spec(path)

    def test_declared_model_helper_import_is_isolated(self):
        from verilog_generator.models.golden import run_model
        template = Path(__file__).resolve().parents[2] / "skills/readable-verilog-spec/references/capture-spec.json"
        with tempfile.TemporaryDirectory() as tmp:
            spec, model = Path(tmp, "spec.json"), Path(tmp, "model.py")
            helper = Path(tmp, "capture_math.py")
            helper.write_text("def capture(q, r):\n    return 0 if r['reset'] else r['d'] if r['en'] else q\n")
            model.write_text("import json, sys\nfrom capture_math import capture\nq=0\nrows=[]\n"
                             "for row in json.load(sys.stdin)['case']['inputs']:\n"
                             "    q=capture(q,row)\n    rows.append({'q':q})\nprint(json.dumps(rows))\n")
            doc = json.loads(template.read_bytes())
            doc["model_dependencies"] = []
            spec.write_text(json.dumps(doc))
            self.assertFalse(run_model(spec, model)["passed"])
            doc["model_dependencies"] = [helper.name]
            spec.write_text(json.dumps(doc))
            result = run_model(spec, model)
            self.assertTrue(result["passed"], result.get("error"))
            self.assertIn(helper.name, result["model_dependencies"])

    def test_unillustrated_stimuli_obey_actual_port_names_and_widths(self):
        example = Path(__file__).resolve().parents[2] / "skills/readable-verilog-spec/references/capture-spec.json"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "spec.json")
            doc = json.loads(example.read_bytes())
            doc["timing_diagrams"] = doc["timing_diagrams"][:1]
            for pin, value in (("nen", 1), ("en", 7), ("d", 256), ("q", 1)):
                for sparse in (False, True):
                    with self.subTest(pin=pin, sparse=sparse):
                        case = {"id": "extra", "checks": [{"cycle": 0, "outputs": {"q": 0}}]}
                        if sparse:
                            case.update(cycles=1, input_changes=[{"cycle": 0, "set": {pin: value}}])
                        else:
                            case["inputs"] = [{pin: value}]
                        doc["model_cases"][-1] = case
                        path.write_text(json.dumps(doc))
                        with self.assertRaisesRegex(ValueError, pin):
                            load_spec(path)
            case.update(parameters={"C_WIDTH": 9}, input_changes=[{"cycle": 0, "set": {"d": 256}}])
            path.write_text(json.dumps(doc))
            self.assertTrue(load_spec(path))

    def test_init_spec_guide_drives_a_multimodule_wave(self):
        from verilog_generator.models.golden import cases_for
        from verilog_generator.specs.specification import create_draft
        fixture = Path(__file__).resolve().parents[2] / "skills/readable-verilog-spec/references/capture-spec.json"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "spec.json")
            report = create_draft(["capture", "aux"], path)
            doc = json.loads(path.read_bytes())
            self.assertEqual(doc["model_top"], "")
            self.assertNotIn("sample_en", path.read_text())
            example = report["authoring"]["example"]
            for term in ("公式", "分解", "伪代码", "总级数", "逐级注释"):
                self.assertIn(term, report["authoring"]["implementation"])
            standalone = Path(tmp, "example.json")
            standalone.write_text(json.dumps(example))
            self.assertEqual(cases_for(standalone)[2], {"o_valid"})
            top = json.loads(fixture.read_bytes())
            aux = json.loads(fixture.read_bytes())
            for module in (top, aux):
                for key in ("schema", "implementation_target", "model_cases"):
                    module.pop(key)
            aux["name"] = "aux"
            for wave in aux["timing_diagrams"]:
                wave.pop("model_case", None)
            # Apply the returned example to the capture ports; the other module retains explicit samples.
            top["timing_diagrams"] = example["timing_diagrams"]
            doc.update(modules=[top, aux], model_top="capture", input_defaults=example["input_defaults"],
                       model_cases=example["model_cases"])
            path.write_text(json.dumps(doc).replace('"i_en"', '"en"').replace('"o_valid"', '"q"'))
            modules = load_spec(path)
            self.assertEqual(modules["capture"][0]["timing_diagrams"][0]["samples"],
                             [{"en": 0, "q": "x"}, {"en": 1, "q": 1}])
            self.assertEqual(modules["aux"][0]["timing_diagrams"], aux["timing_diagrams"])

    def test_derived_wave_uses_stimulus_and_only_observed_outputs(self):
        from verilog_generator.models.golden import cases_for
        from verilog_generator.specs.specification import draft_issues
        original = Path(__file__).resolve().parents[2] / "skills/readable-verilog-spec/references/capture-spec.json"
        doc = json.loads(original.read_bytes())
        diagram = doc["timing_diagrams"][0]
        samples = diagram.pop("samples")
        diagram["signals"] = list(samples[0])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "spec.json")
            path.write_text(json.dumps(doc))
            module, ports = load_spec(path)["capture"]
            derived = module["timing_diagrams"][0]
            self.assertEqual(derived["samples"], samples)
            self.assertEqual(diagram_wave(derived, ports), diagram_wave({**diagram, "samples": samples}, ports))
            self.assertFalse(draft_issues(doc))
            self.assertEqual(cases_for(path)[1], cases_for(original)[1])
            diagram.update(start_cycle=1, cycles=2)
            doc["model_cases"][0]["checks"].pop()
            path.write_text(json.dumps(doc))
            modules = load_spec(path)
            window = modules["capture"][0]["timing_diagrams"][0]
            self.assertEqual(window["samples"], [samples[1], {**samples[2], "q": "x"}])
            write_specs(modules, Path(tmp, "doc"))
            self.assertEqual(json.loads(Path(tmp, "doc/capture/waveforms/hold.json").read_bytes()),
                             diagram_wave(window, ports))
            for invalid in ({"cycles": 3}, {"start_cycle": 2, "cycles": 1}, {"signals": ["en", "typo"]},
                            {"signals": ["q", "q"]}, {"samples": samples}, {"model_case": "absent"}):
                doc["timing_diagrams"][0] = {**diagram, **invalid}
                path.write_text(json.dumps(doc))
                with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, "timing_diagrams"):
                    load_spec(path)

    def test_shared_input_defaults_fix_sparse_cases_without_rewriting_vectors(self):
        from verilog_generator.models.golden import cases_for
        example = Path(__file__).resolve().parents[2] / "skills/readable-verilog-spec/references/capture-spec.json"
        document = json.loads(example.read_bytes())
        expected = cases_for(example)[1]
        # Keep one old dense case and express the others as changes from common initial values.
        baseline = expected[0]["inputs"][0]
        for case in document["model_cases"][:2]:
            previous = baseline
            changes = []
            inputs = case.pop("inputs")
            for i, row in enumerate(inputs):
                delta = {k: v for k,v in row.items() if v != previous[k]}
                if delta or i == 0:
                    changes.append({"cycle": i, "set": delta})
                previous = row
            case.update(cycles=len(inputs), input_changes=changes)
        with tempfile.TemporaryDirectory() as tmp:
            spec = Path(tmp) / "spec.json"
            spec.write_text(json.dumps(document))
            with self.assertRaisesRegex(ValueError, r"(?s)model_cases\[0\].*input_defaults.*model_cases\[1\]"):
                cases_for(spec)
            document["input_defaults"] = baseline
            spec.write_text(json.dumps(document))
            self.assertEqual(cases_for(spec)[1], expected)
            document["input_defaults"] = {"q": 0}
            spec.write_text(json.dumps(document))
            with self.assertRaisesRegex(ValueError, "实际输入端口"):
                cases_for(spec)

    def test_input_changes_match_dense_model_and_export(self):
        from verilog_generator.models.golden import cases_for
        from verilog_generator.specs.specification import draft_issues, expand_case_inputs, load_spec, write_specs

        example = Path(__file__).resolve().parents[2] / "skills/readable-verilog-spec/references/capture-spec.json"
        doc = json.loads(example.read_bytes())
        case = doc["model_cases"][0]
        dense = case.pop("inputs")
        changes = [{"cycle": 0, "set": dense[0]}]
        for i in range(1, len(dense)):
            changes.append({"cycle": i, "set": {k: v for k, v in dense[i].items() if dense[i-1][k] != v}})
        case.update(cycles=len(dense), input_changes=changes)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "spec.json"
            p.write_text(json.dumps(doc))
            self.assertFalse(draft_issues(doc))
            self.assertEqual(cases_for(p)[1], cases_for(example)[1])
            output = Path(tmp) / "docs"
            write_specs(load_spec(p), output)
            exported = json.loads((output / doc["name"] / "model_cases" / (case["id"] + ".json")).read_bytes())
            self.assertEqual(exported["inputs"], dense)
            self.assertEqual(exported["checks"], case["checks"])
        simple = {"cycles": 5, "input_changes": [{"cycle": 0, "set": {"en": 0}}, {"cycle": 2, "set": {"en": 1}}]}
        self.assertEqual([v["en"] for v in expand_case_inputs(simple, "case")["inputs"]], [0, 0, 1, 1, 1])
        for invalid in ({**simple, "inputs": dense}, {**simple, "cycles": 2},
                        {**simple, "input_changes": changes[1:]},
                        {**simple, "input_changes": [changes[0], changes[0]]},
                        {**simple, "input_changes": [changes[0], {"cycle": 1, "set": {"typo": 0}}]}):
            with self.assertRaisesRegex(ValueError, "input_changes"):
                expand_case_inputs(invalid, "case")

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

    def test_pipeline_behavior_preserves_math_and_indentation(self):
        from verilog_generator.specs.specification import center_tables, prose_points
        behavior = (
            "$y = a \\times b + c$\n\n```text\n// 共 2 级流水线\n"
            "// 第 1 级：相乘和加数对齐\n    p, c_s1 ← a × b, c\n"
            "// 第 2 级：相加\n    y ← p + c_s1\n```"
        )
        self.assertEqual(center_tables("\n".join(prose_points(behavior))), behavior + "\n")

    def test_formal_spec_sections_are_bound_to_module(self):
        template = Path(__file__).resolve().parents[2] / "skills/readable-verilog-spec/references/capture-spec.json"
        modules = load_spec(template)
        module, _ = modules["capture"]
        module["description"] = ("# 采样寄存器\n## 修订记录\n明确复位与写使能的优先级。\n"
                                 "## 引言\n时序图使用 WaveDrom [1]。\n## 模块概述\n存储一个字。\n"
                                 "## 结论\n复位优先。\n## 参考资料\n[1] WaveDrom contributors, *WaveDrom*, ver. 3.6.1, GitHub. Accessed: Dec. 29, 2026. [Online]. Available: <https://github.com/wavedrom/wavedrom>")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            files = write_specs(modules, root)
            self.assertIn("capture/architecture-1.svg", files)
            text = (root / "capture/capture_spec.md").read_text(encoding="utf8")
            headings = [line for line in text.splitlines() if line.startswith("## ")]
            self.assertEqual(headings[:3], ["## 修订记录", "## 引言", "## 模块概述"])
            self.assertEqual(headings[-2:], ["## 结论", "## 参考资料"])
            self.assertEqual(text.count("复位优先。"), 1)
            self.assertIn("https://github.com/wavedrom/wavedrom", text)
            wave = json.loads((root / "capture/waveforms/hold.json").read_bytes())
            self.assertEqual(wave["head"]["tick"], 0)

    def test_ieee_reference_validation(self):
        from verilog_generator.specs.specification import reference_list
        paper = "[1] G. A. Constantinides, P. Y. K. Cheung, and W. Luk, “Wordlength optimization for linear digital signal processing,” *IEEE Trans. Comput.-Aided Design Integr. Circuits Syst.*, vol. 22, no. 10, pp. 1432–1442, Oct. 2003, doi: [10.1109/TCAD.2003.818119](https://doi.org/10.1109/TCAD.2003.818119)."
        repo = "[2] WaveDrom contributors, *WaveDrom*, ver. 3.6.1, GitHub. Accessed: Dec. 29, 2026. [Online]. Available: <https://github.com/wavedrom/wavedrom>"
        standard = "[3] *IEEE Standard for Verilog Hardware Description Language*, IEEE Std 1364-2005, IEEE, 2006."
        body = "位宽 [1]，绘图 [2]，再次引用 [1]，标准 [3]。a[7] 与 `wire [9]`。"
        self.assertEqual(reference_list("\n".join([paper, repo, standard]), body),
                         "\n\n".join([paper, repo, standard]))
        bare = repo.replace("<", "").replace(">", "").replace("[2]", "[1]")
        self.assertIn("<https://github.com/wavedrom/wavedrom>", reference_list(bare, "时序图 [1]。"))
        for bad in ("GitHub", "[1] Paper: title", "[1] DOI: 10.1109/TCAD.2003.818119",
                    repo.replace("[2]", "[1]").replace("/wavedrom/wavedrom", "/wavedrom"),
                    paper.replace("“", ""), paper.replace("2003,", "TBD,")):
            with self.subTest(entry=bad), self.assertRaises(ValueError):
                reference_list(bad, "资料 [1]。")
        for wrong in ("只引用 [1]", "倒序 [2]、[1]", "多余 [1]、[2]、[3]"):
            with self.assertRaises(ValueError):
                reference_list(paper + "\n" + repo, wrong)

    def test_spec_preserves_per_pin_conditions_and_declared_metrics(self):
        template = Path(__file__).resolve().parents[2] / "skills/readable-verilog-spec/references/capture-spec.json"
        modules = load_spec(template)
        module, ports = modules["capture"]
        module["description"] = ("# 数据寄存器\n\n采入数据。\n\n### 主要技术指标\n\n"
                                 "| 项目 | 技术指标 |\n|---|---|\n| 采入间隔 | 1 拍 |")
        module["parameters"] = []
        for port in ports:
            if port["width"] == "C_WIDTH":
                port["width"] = 8
        ports.extend([dict(ports[0], name="wclk", domain="wclk"),
                      dict(ports[2], name="load_n", domain="wclk", event="negedge", active="low",
                           role="写使能", condition="写入时保持为低"),
                      dict(ports[3], name="bypass", domain="comb", event="level",
                           role="旁路", condition="随输入变化")])
        ports[4]["valid_when"] = {"port": "empty", "equals": 0}
        ports.append(dict(ports[4], name="empty", kind="status", width=1, active="high",
                          role="空标志", condition="为空时置位"))
        del ports[-1]["valid_when"]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_specs(modules, root)
            text = (root / "capture/capture_spec.md").read_text(encoding="utf8")
            self.assertIn("# 数据寄存器　capture", text)
            self.assertIn("| 采入间隔 | 1 拍 |", text)
            self.assertNotIn("### 配置参数", text)
            self.assertIn("写使能（wclk 下降沿，低电平有效）。写入时保持为低", text)
            self.assertIn("旁路（组合逻辑）。随输入变化", text)
            self.assertIn("仅在 empty == 0 时比较载荷", text)
            self.assertNotIn("模型场景 ", text)
            self.assertIn("**表 2　模块信号接口**", text)

    def test_examples_link_input_combinations_to_visible_results(self):
        example = Path(__file__).resolve().parents[2] / "skills/readable-verilog-spec/references/capture-spec.json"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_specs(load_spec(example), root)
            md = (root/"capture/capture_spec.md").read_text(encoding="utf-8")
            self.assertEqual(md.count("**图 "), 4)
            self.assertIn("## 引言", md)
            self.assertIn("## 结论", md)
            self.assertNotIn("## 修订记录", md)
            drawing = ElementTree.parse(root / "capture/architecture-1.svg")
            self.assertIn("数据保持寄存器", "".join(drawing.getroot().itertext()))
            self.assertIn("如图 2 所示", md)
            self.assertIn("| 信号名称 | 方向 | 位宽（bit） | 功能说明与采样条件 |", md)
            self.assertIn("|:---:|:---:|:---:|:---|", md)
            self.assertIn("| d | Input | C_WIDTH（默认 8 位） | 待采数据（上升沿）。满足接受条件的边沿采样。 |", md)
            self.assertIn("观察沿后结果，持续到下一次更新", md)
            self.assertIn("### 主要技术指标", md)
            self.assertNotIn("代码注释语言", md)
            self.assertNotIn("（sequential）", md)
            self.assertIn("冲突沿后 q=0", md)
            self.assertNotIn('<div', md)
            self.assertNotIn('</div>', md)
            for diagram in json.loads(example.read_bytes())["timing_diagrams"]:
                label = diagram["id"]
                self.assertIn(f"![{label}](waveforms/{label}.svg)", md.splitlines())
                self.assertTrue((root / "capture" / "waveforms" / f"{label}.svg").is_file())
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
            from verilog_generator.formatting.render import format_file
            header = (Path(__file__).resolve().parents[1]/"checks/module_header.txt").read_text(encoding="utf8")
            rtl.write_text(header.replace("UNIT", "choose").replace("PURPOSE_EN", "Select one input.").replace("PURPOSE_ZH", "选择输入。")
                           + "\nmodule choose(\ninput a, // first input\ninput b, // second input\ninput sel, // select b\noutput y // selected input\n);"
                             "\n// Route the selected input.\nassign y=sel?b:a;endmodule", encoding="utf8")
            format_file(rtl, write=True)
            tb.write_text('module witness;reg a,b,s;wire y;choose dut(a,b,s,y);initial begin a=0;b=1;s=0;'
                          '#1;$display("RVG_TRACE %0d",y);s=1;#1;$display("RVG_TRACE %0d",y);$finish;end endmodule')
            spec.write_text(json.dumps({"name": "choose", "ports": [
                {"name": name, "direction": "output" if name == "y" else "input"} for name in ("a", "b", "sel", "y")],
                "timing_diagrams": [{"id": "toggle", "wavejson": {"signal": [{"name": "sel", "wave": "01"}]}}]}))
            expected.write_text("[0,1]")
            result = deliver(spec, root / "good", [rtl], [tb], "witness", expected)
            self.assertTrue(result["passed"], result)
            self.assertTrue((root / "good/choose/choose_spec.md").is_file())
            original = tb.read_text()
            for index, marker in enumerate(("FAIL", "PASS\\nFAIL: mismatch")):
                with self.subTest(marker=marker):
                    tb.write_text(original.replace("$finish;", f'$display("{marker}");$finish;'))
                    refused = deliver(spec, root / f"mixed-{index}", [rtl], [tb], "witness", expected)
                    self.assertFalse(refused["passed"])
                    self.assertEqual(refused["functional_verdict"], "fail")
            tb.write_text(original.replace("choose dut(a,b,s,y);", "assign y=s;"))
            self.assertFalse(deliver(spec, root / "unbound", [rtl], [tb], "witness", expected)["passed"])
            tb.write_text(original.replace("$finish;", '$display("GOOD");$finish;'))
            self.assertTrue(deliver(spec, root / "custom", [rtl], [tb], "witness", expected,
                                    pass_marker="GOOD", fail_marker="BAD")["passed"])
            tb.write_text(original.replace("$finish;", '$display("GOOD");$display("BAD: data");$finish;'))
            self.assertFalse(deliver(spec, root / "custom-fail", [rtl], [tb], "witness", expected,
                                     pass_marker="GOOD", fail_marker="BAD")["passed"])
            tb.write_text(original)
            expected.write_text("[1,1]")
            self.assertFalse(deliver(spec, root / "bad", [rtl], [tb], "witness", expected)["passed"])
            expected.write_text("[0,1]")
            doc = json.loads(spec.read_bytes())
            doc["implementation_target"] = {"simulator": "XSim", "simulator_path": "Z:/missing/xsim"}
            spec.write_text(json.dumps(doc))
            external = deliver(spec, root / "external", [rtl], [tb], "witness", expected)
            self.assertFalse(external["passed"])
            self.assertNotIn("simulation", external)

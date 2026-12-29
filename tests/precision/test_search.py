"""Check the range bound against exhaustive integer grids and the real dispatcher."""
import json
from fractions import Fraction
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from verilog_generator.dispatch import dispatch
from verilog_generator.precision.replay import collect
from verilog_generator.precision.search import search, signal_search


class PrecisionSearch(unittest.TestCase):
    def test_masked_twos_complement_and_checkpoint(self):
        ports = {"y": {"kind": "data", "valid_when": {"port": "ready_n", "equals": 0}},
                 "ready_n": {"kind": "status"}}
        sig = dict(name="d", output="y", encoding="bits", signed=True, width=8, fraction=2,
                   min=-2, max=1, max_abs_error=0)
        trace = [{"case": "a", "cycle": i, "outputs": {"ready_n": valid, "y": y}}
                 for i, (valid, y) in enumerate([(0, "11111000"), (1, "x"), (0, 4)])]
        result = signal_search(sig, trace, ports=ports)
        self.assertEqual(result["sample_count"], 2)
        self.assertEqual(result["best"]["width"], 4)
        with self.assertRaises(ValueError):
            signal_search(sig, trace, ports=ports, checked={("a", 1, "y")})
        with self.assertRaises(ValueError):
            signal_search({**sig, "output":"ready_n"}, trace, ports=ports)
        trace[1]["outputs"] = {"y":0, "ready_n":"x"}
        with self.assertRaisesRegex(ValueError, "参考有效位"):
            signal_search(sig, trace, ports=ports)

    def test_replay_masks_only_invalid_payload_and_checks_handshake(self):
        ports = {"v": {"kind": "status"}, "y": {"kind": "data", "valid_when": {"port":"v","equals":1}}}
        def trace(v, a, b):
            return [{"case":"a", "cycle":0, "outputs":{"v":v, "y":a}},
                    {"case":"a", "cycle":1, "outputs":{"v":1, "y":b}}]
        golden = {"trace":trace(0, 0, 8)}
        candidate = {"name":"narrow", "widths":{"p":4}, "trace":trace(0, 99, 7)}
        config = {"limits":{"y":1}, "candidates":[candidate]}
        result = search(config, golden, ports=ports)
        self.assertEqual(result["best"]["counts"], {"y":1})
        self.assertIsNone(search(config, golden, ports=ports, checked={("a",0,"y")})["best"])
        candidate["trace"] = trace(1, 0, 8)
        result = search(config, golden, ports=ports)
        self.assertIsNone(result["best"])
        self.assertEqual(result["candidates"][0]["first_failure"]["port"], "v")
        with self.assertRaises(ValueError):
            search({**config, "limits":{"v":1}}, golden, ports=ports)
        candidate["trace"] = trace(0, 0, "1000")
        with self.assertRaisesRegex(ValueError, "整数码"):
            search(config, golden, ports=ports)
        candidate["trace"][1]["cycle"] = 2
        with self.assertRaises(ValueError):
            search(config, golden, ports=ports)

    def test_dispatch_replay_from_model(self):
        def simulate(case, variant):
            self.assertNotIn("checks", case)
            output = {"q":0}
            for row in case["inputs"]:
                if row["reset"]:
                    output["q"] = 0
                elif row["en"]:
                    output["q"] = row["d"] % (1 << variant["widths"]["reg"])
                yield output
        ask = self.question()
        prep = dispatch(self.root, precision_search=("yes", ask["token"]))
        variants = [{"name":f"reg{w}", "widths":{"reg":w}} for w in (8, 7, 6)]
        candidates = collect(self.root / "spec.json", variants, simulate)
        data = {"golden_sha256":prep["baseline"], "limits":{"q":0}, "candidates":candidates}
        Path(prep["path"]).write_text(json.dumps(data))
        review = dispatch(self.root, precision_search=("run", prep["token"]))
        self.assertEqual(review["status"], "review_precision")
        report = json.loads(Path(review["precision_report"]).read_bytes())
        self.assertEqual(report["best"]["name"], "reg7")
        self.assertEqual(report["candidates"][2]["first_failure"]["expected"], 90)
        self.assertEqual(report["candidates"][2]["max_abs_error"]["q"], "64")
        self.assertEqual(dispatch(self.root, precision_search=("keep", review["token"]))["status"], "write_rtl")

    def test_minimum_width_against_all_codes(self):
        for signed in (False, True):
            for frac in range(4):
                for a, b in ((0, 0), (1, 3), (2, 7), (0, 15), (-16, -1), (-9, 10), (-1, 0)):
                    if not signed and a < 0:
                        continue
                    values = [Fraction(i, 1 << frac) for i in range(a, b + 1)]
                    sig = dict(name="d", signed=signed, width=5, fraction=frac,
                               min=str(values[0]), max=str(values[-1]), samples=list(map(str, values)),
                               max_abs_error="1/4")
                    result = signal_search(sig, [])
                    feasible = []
                    for row in result["candidates"]:
                        unit = 1 << row["fraction"]
                        codes = [round(x * unit) for x in values]
                        error = max(abs(x - Fraction(v, unit)) for x, v in zip(values, codes))
                        self.assertEqual(Fraction(row["range_max_abs_error"]), error)
                        self.assertEqual(Fraction(row["sample_max_abs_error"]), error)
                        for width in range(max(1, row["fraction"] + signed), 6):
                            stop = 1 << (width - signed)
                            if min(codes) >= (-stop if signed else 0) and max(codes) < stop:
                                self.assertEqual(row["width"], width)
                                if error <= Fraction(1, 4):
                                    feasible.append(width)
                                break
                    self.assertEqual(result["best"]["width"], min(feasible))

    def test_samples_do_not_replace_range(self):
        sig = dict(name="acc", signed=True, width=16, fraction=8, min=-4, max=3.75,
                   max_abs_error="1/32", samples=[-4, 0, 3.75])
        report = search({"signals":[sig]}, {"trace":[]})
        best = report["signals"][0]["best"]
        self.assertEqual((best["width"], best["fraction"]), (7, 4))
        self.assertEqual(best["sample_max_abs_error"], "0")
        self.assertEqual(best["range_max_abs_error"], "1/32")
        self.assertEqual(report["storage_bits"]["saved"], 9)
        for bad in ({"width":0}, {"min":-500}, {"signed":False}, {"fraction":16}, {"samples":[]},
                    {"samples":[4]}, {"max_abs_error":-1}, {"max":"NaN"}, {"output":"q"}):
            with self.assertRaises(ValueError):
                signal_search({**sig, **bad}, [])

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        template = Path(__file__).resolve().parents[2] / "skills/readable-verilog-spec/references/capture-spec.json"
        doc = json.loads(template.read_bytes())
        doc["model_dependencies"] = []
        (self.root / "spec.json").write_text(json.dumps(doc))
        self.model = self.root / "model.py"
        self.model.write_text("import json,sys\nq=0\ntrace=[]\n"
                              "for x in json.load(sys.stdin)['case']['inputs']:\n"
                              "    q=0 if x['reset'] else x['d'] if x['en'] else q\n"
                              "    trace.append({'q':q})\nprint(json.dumps(trace))\n")

    def question(self):
        pending = dispatch(self.root)
        with patch("verilog_generator.dispatch.approve_revision"):
            question = dispatch(self.root, confirm=pending["revision"])
        self.assertEqual(question["status"], "await_precision_choice")
        self.assertEqual(question["next_skill"], "readable-verilog-generator")
        self.assertEqual(question["next_action"]["kind"], "ask_user")
        return question

    def test_no_implicit_or_stale_consent(self):
        with patch("verilog_generator.precision.search.search", side_effect=AssertionError):
            ask = self.question()
            self.assertEqual(dispatch(self.root)["token"], ask["token"])
            with self.assertRaises(ValueError):
                dispatch(self.root, precision_search=("run", ask["token"]))
            self.model.write_text(self.model.read_text()+"\n# changed\n")
            with self.assertRaises(ValueError):
                dispatch(self.root, precision_search=("yes", ask["token"]))
            updated = dispatch(self.root)
            self.assertEqual(dispatch(self.root, precision_search=("no", updated["token"]))["status"], "write_rtl")
            self.assertEqual(dispatch(self.root)["status"], "write_rtl")

    def test_cli_search_and_review(self):
        def invoke(argv):
            proc = subprocess.run([*argv, "--brief"], capture_output=True, timeout=30)
            self.assertEqual(proc.returncode, 1, proc.stderr)
            return json.loads(proc.stdout)
        ask = self.question()
        frozen = Path(ask["golden"]).read_bytes()
        prep = invoke(ask["next_action"]["argv_yes"])
        self.assertEqual(prep["next_skill"], "readable-verilog-precision")
        self.assertEqual(prep["stage_progress"]["current_stage"], "model")
        path = Path(prep["path"])
        cfg = {"golden_sha256": "outdated", "signals":[dict(name="q", width=8, signed=False,
                fraction=0, min=0, max=255, max_abs_error=0, output="q")]}
        path.write_text(json.dumps(cfg))
        with self.assertRaises(ValueError):
            dispatch(self.root, precision_search=("run", prep["token"]))
        cfg["golden_sha256"] = prep["baseline"]
        path.write_text(json.dumps(cfg))
        review = invoke(prep["next_action"]["resume_after_work"])
        self.assertEqual(review["status"], "review_precision")
        report = json.loads(Path(review["precision_report"]).read_bytes())
        self.assertEqual(report["signals"][0]["best"]["width"], 8)
        self.assertEqual(dispatch(self.root)["status"], "review_precision")
        self.assertEqual(invoke(review["next_action"]["argv_keep"])["status"], "write_rtl")
        self.assertEqual(Path(ask["golden"]).read_bytes(), frozen)

    def test_revise_returns_to_spec(self):
        ask = self.question()
        prep = dispatch(self.root, precision_search=("yes", ask["token"]))
        Path(prep["path"]).write_text(json.dumps({"golden_sha256":prep["baseline"], "signals":[
            dict(name="intermediate", width=12, fraction=3, min=0, max=4,
                 signed=False, max_abs_error=0.25, samples=[0, 1.5, 4])]}))
        review = dispatch(self.root, precision_search=("run", prep["token"]))
        self.assertEqual(dispatch(self.root, reopen=review["next_action"]["argv_revise"][-1])["status"], "revise")
        self.assertEqual(dispatch(self.root)["status"], "revise")
        doc = json.loads((self.root / "spec.json").read_bytes())
        doc["constraints"] = ["Keep the current external output width"]
        (self.root / "spec.json").write_text(json.dumps(doc))
        updated = self.question()
        self.assertNotEqual(updated["token"], ask["token"])
        with self.assertRaises(ValueError):
            dispatch(self.root, precision_search=("yes", ask["token"]))

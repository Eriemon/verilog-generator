"""Regression checks for PDS workflow evidence, independent of vendor installations."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import urlsplit
from tools.install_suite import checks


SUITE = Path(__file__).resolve().parents[2] / "skills/readable-verilog-pds"


class PdsAcceptance(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.work = Path(temporary.name)

    def run_script(self, task, script, *args, status):
        path = SUITE / ("readable-verilog-pds-" + task) / "scripts" / script
        proc = subprocess.run([sys.executable, str(path), *map(str, args)], cwd=self.work,
                              capture_output=True, text=True, check=False)
        result = json.loads(proc.stdout)
        self.assertEqual(result["status"], status, result)
        good = {"fields_checked", "inspected", "matched", "passed", "compiled", "clock_pair_met"}
        self.assertEqual(proc.returncode == 0, status in good, proc.stderr)
        return result

    def test_spec_checks_documented_example_and_pending_requirements(self):
        doc = (SUITE / "readable-verilog-pds-spec-generator/examples/workflows.md").read_text(encoding="utf-8")
        spec = json.loads(re.search(r"```json\n(.*?)\n```", doc, re.S)[1])
        shipped = SUITE / "readable-verilog-pds-spec-generator/examples/design_spec.json"
        self.assertEqual(spec, json.loads(shipped.read_text(encoding="utf-8")))
        path = self.work / "spec.json"
        path.write_text(json.dumps(spec))
        self.run_script("spec-generator", "check_spec.py", path, status="fields_checked")
        spec["global_constraints"]["unresolved_requirements"] = ["clock selection"]
        path.write_text(json.dumps(spec))
        self.run_script("spec-generator", "check_spec.py", path, status="needs_review")

    def test_guides_keep_runnable_inputs_local_and_cite_official_documents(self):
        guides = sorted(SUITE.glob("*/SKILL.md"))
        self.assertEqual({g.parent.name for g in guides},
                         {n for n, parent in checks["VENDOR_GROUPS"].items() if parent == SUITE.name})
        self.assertEqual({p.name for p in SUITE.iterdir()}, {"README.md", *(p.parent.name for p in guides)})
        for guide in guides:
            body = guide.read_text(encoding="utf-8")
            self.assertIn(f"${guide.parent.name} ", body)
            description = re.search(r"(?m)^description: (.+)$", body)
            self.assertIsNotNone(description, guide)
            self.assertTrue(description[1].isascii(), guide)
            self.assertRegex(description[1], r"[A-Za-z]+ [A-Za-z]+")
            citations = body.split("\n## 官方文档依据\n", 1)
            self.assertEqual(len(citations), 2, guide)
            pango_manuals = []
            for target in re.findall(r"\]\(([^)]+)\)", body):
                address = urlsplit(target)
                if address.scheme or address.netloc:
                    self.assertEqual(address.scheme, "https", target)
                    self.assertIn(address.netloc, {"pangomicro.com", "www.pangomicro.com",
                                                   "docs.amd.com", "steveicarus.github.io"}, target)
                    self.assertIn(f"]({target})", citations[1], target)
                    if address.netloc in {"pangomicro.com", "www.pangomicro.com"} and (
                            address.path.endswith(".pdf") or
                            (guide.parent.name.removeprefix(SUITE.name + "-") in checks["ADDITIONAL_VENDOR_TASKS"]["pds"]
                             and address.path == "/resources/software/pds/")):
                        pango_manuals.append(target)
                    continue
                resolved = (guide.parent / target).resolve()
                self.assertTrue(resolved.is_relative_to(guide.parent.resolve()), (guide, target))
                self.assertTrue(resolved.is_file(), (guide, target))
            self.assertTrue(pango_manuals, guide)
            scripts = re.findall(r"\]\((scripts/[^)]+\.py)\)", body)
            self.assertTrue(scripts, guide)
            for script in scripts:
                result = subprocess.run([sys.executable, str(guide.parent / script), "--help"],
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_ip_requires_exact_value_and_real_module_declaration(self):
        path = self.work / "ip.idf"
        path.write_text("<ip_inst><header><instance>fifo</instance></header><param_list>"
                        "<param><name>WIDTH</name><value>32</value></param></param_list></ip_inst>")
        wrapper = self.work / "fifo.v"
        wrapper.write_text("// module fifo();\nmodule fifo_other(); endmodule")
        args = ("ip-configurator", "check_idf.py", path, "--expect", "WIDTH=32", "--wrapper", wrapper)
        self.run_script(*args, status="mismatch")
        wrapper.write_text("module fifo(); endmodule")
        self.run_script(*args, status="matched")
        self.run_script("ip-configurator", "check_idf.py", path, "--expect", "WIDTH=8", status="mismatch")

    @unittest.skipUnless(shutil.which("iverilog") and shutil.which("vvp"), "requires Icarus and vvp")
    def test_simulation_checks_the_runtime_marker(self):
        sample = SUITE / "readable-verilog-pds-simulate-rtl/examples"
        args = ("simulate-rtl", "run_simulation.py", "--top", "tb_top", sample / "rtl/top.v",
                sample / "tb/tb_top.sv", "--pass-line")
        self.run_script(*args, "PASS tb_top: 3 comparisons", status="passed")
        self.run_script(*args, "PASS tb_top: 4 comparisons", status="no_completion_marker")

    def test_compile_error_dominates_completion_and_truncation_is_incomplete(self):
        log = self.work / "compile.log"
        for text, status in [('W: warning\n', "incomplete"), ('Process "Compile" done.\n', "compiled"),
                             ('E: unresolved module\nProcess "Compile" done.\n', "failed")]:
            log.write_text(text, encoding="utf-16")
            self.run_script("rtl-elaboration-analysis", "analyze_compile.py", log, status=status)

    def test_empty_and_violated_clock_pair_cannot_pass(self):
        clock = "Clock Summary:\n----\nclk 10.000 {0 5} Declared 2 0 {clk}\n====\n"
        setup = "Setup Summary(Slow Corner):\n----\nclk clk 0.2 0 0 2\n====\n"
        hold = "Hold Summary(Slow Corner):\n----\nclk clk 0.1 0 0 2\n====\n"
        footer = "Total real time to report_timing completion : 1s\n"
        path = self.work / "sample.rtr"
        for summary, status in [(setup + hold, "clock_pair_met"), (setup, "insufficient"),
                                (setup + hold.replace("0.1 0 0", "-0.1 -0.1 1"), "violation")]:
            path.write_text(clock + summary + footer)
            self.run_script("timing-methodology-checks", "check_timing.py", path,
                            "--clock", "clk", "--period", "10", status=status)

    def test_probe_bit_and_depth_must_match_saved_fic(self):
        path = self.work / "capture.fic"
        fields = ["clockChannel=clk", "dataDepth=512", "dataEqualsTrigger=true", "triggerChannel<0><0>=d"]
        path.write_text("\n".join("Project.unit<0>." + field for field in fields))
        args = ("netlist-debug-insert", "check_fic.py", path, "--clock", "clk", "--depth", "512", "--probe")
        self.run_script(*args, "0.0=d", status="matched")
        self.run_script(*args, "0.1=d", status="mismatch")

    def test_worst_reported_path_excludes_other_launch_clocks(self):
        summary = "Clock Summary:\n----\nclk 10 0\n====\n"
        for kind in ("Setup", "Hold"):
            summary += f"{kind} Summary(Slow Corner):\n----\nclk clk 0.1 0 0 2\n====\n"
        paths = []
        for start, launch, slack in (("r1/CLK", "clk", "0.2"), ("r2/CLK", "clk", "0.1"),
                                     ("other/CLK", "async", "-1.0")):
            paths.append(f"Startpoint : {start}\nEndpoint : r3/D\nPath Type : max (slow corner)\n"
                         f" Clock {launch} (rising edge)\n Clock clk (rising edge)\n Slack (MET) {slack}\n")
        report = self.work / "path.rtr"
        report.write_text(summary + "".join(paths) + "Total real time to report_timing completion : 1s\n")
        result = self.run_script("timing-methodology-checks", "check_timing.py", report,
                                 "--clock", "clk", "--period", "10", status="clock_pair_met")
        worst, = result["worst_reported_paths"]
        self.assertEqual((worst["startpoint"], worst["endpoint"], worst["slack_ns"]), ("r2/CLK", "r3/D", 0.1))

    def test_rebuild_refuses_to_credit_an_input_as_a_generated_file(self):
        script = self.work / "top.tcl"
        script.write_text("compile -top_module top")
        result = self.run_script("revision-control", "rebuild_project.py", "--source", self.work,
                                 "--work", self.work / "new", "--script", "top.tcl", "--action", "Compile",
                                 "--artifact", "top.tcl", status="blocked")
        self.assertIn("distinct", result["reason"])
        self.assertFalse((self.work / "new").exists())

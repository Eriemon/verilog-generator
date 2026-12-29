"""Exercise each skill from a directory containing only that skill's files."""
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


ROOT = Path(__file__).resolve().parents[2]
VENDORS = ("td", "gowin", "elinx", "efinity", "lattice", "libero", "fuxi")


class StandaloneSkills(unittest.TestCase):
    def test_failure_overrides_pass_with_zero_exit(self):
        with tempfile.TemporaryDirectory() as tmp:
            tb = Path(tmp, "tb.v")
            for vendor in (*VENDORS, "pds"):
                group = "readable-verilog-" + vendor
                script = ROOT / "skills" / group / (group + "-simulate-rtl") / "scripts/run_simulation.py"
                for marker in ("FAIL", "TB_FAIL", "fail"):
                    with self.subTest(vendor=vendor, marker=marker):
                        tb.write_text(f'module tb; initial begin $display("PASS"); $display("{marker}: wrong data"); '
                                      '$finish; end endmodule')
                        result = self.run_command(tmp, sys.executable, "-IB", script, "--top", "tb",
                                                  "--pass-line", "PASS", tb, success=False)
                        self.assertIn(f"{marker}: wrong data", result.stdout)

    def run_command(self, cwd, *command, success=True):
        result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, errors="replace", timeout=60)
        self.assertEqual(result.returncode == 0, success, (command, result.stdout, result.stderr))
        return result

    def exercise(self, role, root):
        example = root / "examples"
        scripts = root / "scripts"
        python = [sys.executable, "-I", "-B"]
        rtl, tb = "registered_rom.v", "tb_registered_rom.sv"
        if (scripts / "check_project_inputs.py").is_file():
            hpr = example / "rom_inputs.hpr"
            args = [*python, scripts / "check_project_inputs.py", hpr]
            self.assertEqual(json.loads(self.run_command(example, *args).stdout)["top"], "registered_rom")
            hpr.write_bytes(hpr.read_bytes().replace(b"registered_rom.v", b"missing.v"))
            result = self.run_command(example, *args, success=False)
            self.assertEqual(json.loads(result.stdout)["missing"], ["$(PRJ_DIR)/missing.v"])
        if role == "spec-generator":
            args = [*python, scripts / "check_design_spec.py", "design_spec.json", rtl]
            self.run_command(example, *args)
            spec = example / "design_spec.json"
            value = json.loads(spec.read_bytes())
            value["ports"]["q"]["bits"] = 7
            spec.write_text(json.dumps(value))
            self.assertIn("q:", self.run_command(example, *args, success=False).stdout)
        elif role == "ip-configurator":
            args = [*python, scripts / "read_ports.py", rtl, "--top"]
            result = self.run_command(example, *args, "registered_rom")
            self.assertEqual([(p["name"], p["bits"]) for p in json.loads(result.stdout)],
                             [("clk", 1), ("addr", 2), ("q", 8)])
            self.run_command(example, *args, "absent_module", success=False)
            self.run_command(example, "iverilog", "-g2012", "-s", "tb_registered_rom", "-o", "rom.vvp", rtl, tb)
            self.assertIn("ROM_PASS words=4 holds=3", self.run_command(example, "vvp", "rom.vvp").stdout)
        elif role == "simulate-rtl":
            args = [*python, scripts / "run_simulation.py", "--top", "tb_registered_rom",
                    "--pass-line", "ROM_PASS words=4 holds=3", rtl, tb]
            self.run_command(example, *args)
            source = example / rtl
            source.write_bytes(source.read_bytes().replace(b"8'ha5", b"8'ha4"))
            self.assertIn("ROM_FAIL", self.run_command(example, *args, success=False).stdout)
        elif role == "rtl-elaboration-analysis":
            args = ["iverilog", "-g2012", "-s", "tb_registered_rom", "-o", "elab.vvp"]
            error = self.run_command(example, *args, tb, success=False)
            (example / "elaborate.log").write_text(error.stderr, encoding="utf8")
            report = self.run_command(example, *python, scripts / "index_diagnostics.py", "elaborate.log")
            self.assertIn("Unknown module type: registered_rom", report.stdout)
            self.run_command(example, *args, rtl, tb)
        elif role in ("timing-methodology-checks", "netlist-debug-insert"):
            if root.name == "readable-verilog-libero-netlist-debug-insert":
                tool, baseline, observed = "check_probe_pins.py", "probe-plan.json", "probe-readback.json"
            elif role == "netlist-debug-insert":
                tool, baseline, observed = "check_probe_readback.py", "probe-plan.json", "probe-readback.json"
            else:
                tool, baseline, observed = "check_timing_readback.py", "design_spec.json", "timing-readback.json"
            args = [*python, scripts / tool, baseline, observed]
            self.run_command(example, *args)
            readback = example / observed
            value = json.loads(readback.read_bytes())
            if tool == "check_probe_pins.py":
                value["assignments"]["frame_valid"] = value["assignments"]["write_enable"]
            elif role == "netlist-debug-insert":
                value["capture"]["q"] = 7
            else:
                value["clocks"][0]["hold_slack_ns"] = -0.08
            readback.write_text(json.dumps(value))
            self.assertTrue(json.loads(self.run_command(example, *args, success=False).stdout)["issues"])
        elif role == "revision-control":
            for name in ("baseline", "rebuilt"):
                build = example / name
                build.mkdir()
                for source in (rtl, tb, "clock.sdc"):
                    shutil.copy(example / source, build)
                self.run_command(build, "iverilog", "-g2012", "-s", "tb_registered_rom", "-o", "rom.vvp", rtl, tb)
                result = self.run_command(build, "vvp", "rom.vvp")
                self.assertIn("ROM_PASS words=4 holds=3", result.stdout)
                (build / "simulation.txt").write_text(result.stdout)
            args = [*python, scripts / "compare_rebuild.py", "rebuild-files.json", "baseline", "rebuilt"]
            self.run_command(example, *args)
            (example / "rebuilt/simulation.txt").unlink()
            self.run_command(example, *args, success=False)
        else:
            self.fail(f"Unexercised skill: {role}")

    def test_hdl_examples_pass_generator_review(self):
        """Review each shipped source set, including testbenches and repeated standalone copies."""
        for vendor in VENDORS:
            group = ROOT / "skills" / f"readable-verilog-{vendor}"
            for entry in sorted(group.glob("*/SKILL.md")):
                sources = sorted(p for p in entry.parent.rglob("*") if p.suffix in (".v", ".sv"))
                if not sources:
                    continue
                cli = [sys.executable, "-m", "verilog_generator"]
                with self.subTest(skill=entry.parent.name):
                    for source in sources:
                        preview = self.run_command(ROOT, *cli, "format", source)
                        self.assertFalse(preview.stdout.strip(), preview.stdout)
                        regions = self.run_command(ROOT, *cli, "format", source, "--check-regions")
                        self.assertTrue(json.loads(regions.stdout)["passed"])
                    review = self.run_command(ROOT, *cli, "review", "--check-only", "--architecture-checks", *sources)
                    report = json.loads(review.stdout)
                    self.assertTrue(report["structural_passed"] and report["comments_passed"])
                    self.assertEqual(report["findings"], [])

    def test_individual_directories(self):
        for vendor in VENDORS:
            group = ROOT / "skills" / f"readable-verilog-{vendor}"
            entries = sorted(group.glob("*/SKILL.md"))
            expected = {n for n, parent in checks["VENDOR_GROUPS"].items() if parent == group.name}
            self.assertEqual({p.parent.name for p in entries}, expected)
            for entry in entries:
                with self.subTest(skill=entry.parent.name), tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp) / entry.parent.name
                    shutil.copytree(entry.parent, root)
                    body = (root / "SKILL.md").read_text(encoding="utf8")
                    self.assertIn(f"name: {root.name}", body.splitlines())
                    metadata = body.split("---", 2)[1]
                    description = re.search(r"^description: (.+)$", metadata, re.MULTILINE)
                    self.assertIsNotNone(description)
                    self.assertTrue(description[1].isascii() and re.search(r"[A-Za-z]", description[1]))
                    self.assertNotRegex(body, r"(?i)ross-ai|verilog_generator")
                    official_domains = {
                        "td": {"www.anlogic.com", "tech.anlogic.com"},
                        "gowin": {"cdn.gowinsemi.com.cn", "www.gowinsemi.com.cn", "www.gowinsemi.com"},
                        "elinx": {"www.ehiway.cn"},
                        "efinity": {"www.efinixinc.com"},
                        "lattice": {"www.latticesemi.com"},
                        "libero": {"ww1.microchip.com", "onlinedocs.microchip.com", "developerhelp.microchip.com"},
                        "fuxi": {"www.hercules-micro.com", "en.hercules-micro.com"},
                    }
                    has_official_document = False
                    for link in re.findall(r"\]\(([^)]+)\)", body):
                        address = urlsplit(link)
                        if address.scheme or address.netloc:
                            self.assertEqual(address.scheme, "https", link)
                            if address.hostname == "github.com":
                                self.assertEqual((vendor, address.path), ("libero", "/polarfire-soc/icicle-kit-reference-design"))
                            else:
                                self.assertIn(address.hostname, official_domains[vendor], link)
                            has_official_document = True
                            continue
                        target = (root / link).resolve()
                        self.assertTrue(target.is_relative_to(root.resolve()) and target.is_file(), link)
                    self.assertTrue(has_official_document, root.name)
                    role = root.name.removeprefix(group.name + "-")
                    if role not in checks["ADDITIONAL_VENDOR_TASKS"][vendor]:
                        self.exercise(role, root)

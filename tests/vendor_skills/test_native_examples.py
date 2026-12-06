"""Run the paired native-format examples verbatim from isolated skill copies."""
import json
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[2]
CASES = (
    ("td", "ip-configurator", "check_bram_geometry.py", "differences"),
    ("gowin", "rtl-elaboration-analysis", "check_active_sources.py", "required_enabled"),
    ("elinx", "simulate-rtl", "check_simulation_marker.py", "status"),
    ("efinity", "spec-generator", "check_project_target.py", "mismatches"),
    ("pds", "ip-configurator", "check_idf.py", "status"),
    ("fuxi", "spec-generator", "check_io_binding.py", "differences"),
    ("lattice", "rtl-elaboration-analysis", "check_radiant_source.py", "declarations"),
    ("libero", "timing-methodology-checks", "find_clock_rows.py", "min_rows"),
    ("td", "netlist-debug-insert", "check_chipwatcher_unit.py", "differences"),
    ("efinity", "netlist-debug-insert", "check_wizard_core.py", "issues"),
)


class NativeExamples(unittest.TestCase):
    def test_scope_and_example_links_stay_with_the_individual_skill(self):
        for vendor in ("td", "gowin", "elinx", "efinity", "pds", "fuxi", "lattice", "libero"):
            group = ROOT / "skills" / ("readable-verilog-" + vendor)
            for entry in sorted(group.glob("*/SKILL.md")):
                with self.subTest(skill=entry.parent.name):
                    body = entry.read_text(encoding="utf-8")
                    title = re.search(r"^# (.+)$", body, re.M)[1]
                    description = re.search(r"^description: (.+)$", body, re.M)[1]
                    self.assertNotRegex(title + " " + description, r"(?i)sample_fifo|registered_rom|PGL100H|512.word")
                    self.assertLess(body.index("## 工程操作"), body.index("](examples/workflows.md)"))
                    example = entry.parent / "examples/workflows.md"
                    for document in (entry, example):
                        for target in re.findall(r"\]\(([^)]+)\)", document.read_text(encoding="utf-8")):
                            address = urlsplit(target)
                            if address.scheme:
                                self.assertEqual(address.scheme, "https")
                                continue
                            linked = (document.parent / address.path).resolve()
                            self.assertTrue(linked.is_relative_to(entry.parent.resolve()) and linked.is_file(), target)

    def test_documented_positive_and_negative_controls(self):
        for vendor, role, script, field in CASES:
            group = "readable-verilog-" + vendor
            source = ROOT / "skills" / group / (group + "-" + role)
            with self.subTest(skill=source.name), tempfile.TemporaryDirectory() as tmp:
                work = Path(tmp) / source.name
                shutil.copytree(source, work)
                entry = (work / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn("](examples/workflows.md)", entry)
                document = (work / "examples/workflows.md").read_text(encoding="utf-8")
                blocks = [block for block in re.findall(r"```shell\n(.*?)\n```", document, re.S)
                          if block.count("python scripts/" + script + " ") >= 2]
                self.assertEqual(len(blocks), 1)
                reports = []
                for n, line in enumerate(blocks[0].splitlines()):
                    argv = shlex.split(line)
                    self.assertEqual(argv[:2], ["python", "scripts/" + script])
                    run = subprocess.run([sys.executable, "-IB", *argv[1:]], cwd=work, capture_output=True,
                                         text=True, errors="replace", timeout=20)
                    self.assertEqual(run.returncode, int(n > 0), (line, run.stdout, run.stderr))
                    reports.append(json.loads(run.stdout))
                self.assertNotEqual(reports[0][field], reports[1][field])
                if vendor == "elinx":
                    self.assertEqual([r["status"] for r in reports], ["passed", "missing_marker", "failed"])

    def test_late_simulator_fatal_overrides_test_marker(self):
        check = ROOT / "skills/readable-verilog-elinx/readable-verilog-elinx-simulate-rtl/scripts/check_simulation_marker.py"
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "sim.txt"
            log.write_text("# [SHORT-TB] PASS\n# ** Fatal: failed after scoreboard\n", encoding="utf8")
            run = subprocess.run([sys.executable, "-IB", check, log, "--tag", "SHORT-TB", "--returncode", "0"],
                                 capture_output=True, text=True, timeout=20)
            self.assertEqual(run.returncode, 1)
            self.assertEqual(json.loads(run.stdout)["first_error"]["line"], 2)

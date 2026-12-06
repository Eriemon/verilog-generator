"""Exercise the published examples and native evidence adapters in isolated skill folders."""
import csv
import json
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

from tools.install_suite import checks


ROOT = Path(__file__).resolve().parents[2]


def skill(vendor, role):
    group = "readable-verilog-" + vendor
    return ROOT / "skills" / group / (group + "-" + role)


class VendorTopics(unittest.TestCase):
    def command(self, root, *args, success=True):
        result = subprocess.run([sys.executable, "-I", "-B", *args], cwd=root,
                                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode == 0, success, (args, result.stdout, result.stderr))
        return result

    def test_examples_run_from_isolated_skill(self):
        for vendor, roles in checks["ADDITIONAL_VENDOR_TASKS"].items():
            for role in roles:
                with self.subTest(vendor=vendor, role=role), tempfile.TemporaryDirectory() as stage:
                    root = Path(stage) / "installed"
                    shutil.copytree(skill(vendor, role), root)
                    guide = root / "examples/workflows.md"
                    body = guide.read_text(encoding="utf-8")
                    example = body.split("## 正常与失败用例", 1)[1].split("\n## ", 1)[0]
                    block = re.search(r"```shell\n(.*?)\n```", example, re.S)[1]
                    self.assertIn(block, (root / "SKILL.md").read_text(encoding="utf-8"))
                    commands = [shlex.split(line) for line in block.splitlines() if line.strip()]
                    self.assertEqual(len(commands), 2)
                    outputs = []
                    for index, (python, *args) in enumerate(commands):
                        self.assertEqual(python, "python")
                        outputs.append(json.loads(self.command(root, *args, success=index == 0).stdout))
                    self.assertNotEqual(*outputs)
                    for link in re.findall(r"\]\(([^)]+)\)", body):
                        target = (guide.parent / link).resolve()
                        self.assertTrue(target.is_relative_to(root) and target.is_file(), link)

    def test_topic_matrix_matches_all_installable_vendor_skills(self):
        path = ROOT / "docs/skills/vendor-topic-coverage.md"
        rows = [line for line in path.read_text(encoding="utf-8").splitlines()
                if line.startswith("|") and "`" in line]
        self.assertEqual(len(rows), 18)
        targets = []
        for row in rows:
            cells = row.strip("|").split("|")
            self.assertEqual(len(cells), 9)
            for vendor, cell in zip(checks["ADDITIONAL_VENDOR_TASKS"], cells[1:]):
                if cell.strip() == "待证":
                    continue
                href = re.fullmatch(r"\[(?:新增|深化)\]\(([^)]+)\)", cell.strip())[1]
                target = (path.parent / href).resolve()
                self.assertTrue(target.is_file(), target)
                self.assertEqual(target.parent.parent.name, "readable-verilog-" + vendor)
                targets.append(target.parent.name)
        self.assertCountEqual(targets, checks["VENDOR_GROUPS"].keys())

    def test_vcd_adapters_preserve_edges_and_reject_an_existing_output(self):
        for vendor in ("gowin", "efinity", "lattice", "libero"):
            with self.subTest(vendor=vendor), tempfile.TemporaryDirectory() as stage:
                root = skill(vendor, "hw-ila-debug")
                output = Path(stage) / "samples.csv"
                cmd = ["scripts/vcd_to_samples.py", "examples/edge_capture.vcd", "--clock", "trace.clk",
                       "--probe", "event=trace.event", "--probe", "data=trace.payload", "--output", output]
                self.command(root, *cmd)
                with output.open(newline="") as stream:
                    rows = list(csv.DictReader(stream))
                for key, wanted in (("vcd_tick", [5, 15, 25, 35, 45]), ("event", [0, 0, 1, 1, 0]),
                                    ("data", [0, 0, 49, 50, 50])):
                    self.assertEqual([int(row[key]) for row in rows], wanted)
                self.command(root, "scripts/check_capture_window.py", output, "--signal", "event",
                             "--index", "2", "--value", "1", "--before", "2", "--after", "2", "--edge")
                self.command(root, *cmd, success=False)
                cmd[3], cmd[-1] = "wrong.clk", Path(stage) / "missing.csv"
                self.command(root, *cmd, success=False)
                self.assertFalse(cmd[-1].exists())

    def test_hmic_training_bit_fields_and_error(self):
        root = skill("pds", "hw-ddrmc-debug")
        cmd = ["scripts/decode_hmic_training.py", "--debug-data", "0x395", "--debug-calib-ctrl"]
        decoded = json.loads(self.command(root, *cmd, "0x0C000000").stdout)
        self.assertEqual([decoded[k] for k in ("coarse_slip_step", "read_clk_ctrl", "gate_win_size",
                                               "dbg_main", "calib_error")], [5, 1, 7, 3, False])
        self.assertTrue(json.loads(self.command(root, *cmd, "0x0C000001", success=False).stdout)["calib_error"])

    def test_prbs_counters_must_share_one_line_rate(self):
        for vendor, roles in checks["ADDITIONAL_VENDOR_TASKS"].items():
            if "hw-gt-debug" not in roles:
                continue
            with self.subTest(vendor=vendor), tempfile.TemporaryDirectory() as stage:
                root = skill(vendor, "hw-gt-debug")
                data = json.loads((root / "examples/observation.json").read_bytes())
                data["end"]["rate_gbps"] *= 2
                path = Path(stage) / "changed.json"
                path.write_text(json.dumps(data))
                out = self.command(root, "scripts/check_prbs_window.py", path, "--limit", "1e-9", success=False)
                self.assertIn("rate", json.loads(out.stdout)["reason"])

    def test_native_tcl_loads_without_touching_a_device(self):
        shell = shutil.which("tclsh")
        if not shell:
            self.skipTest("Tcl interpreter is required")
        cases = (("pds", "hw-ila-debug", "capture_session.tcl", "capture_identity", 0),
                 ("pds", "hw-vio-debug", "read_dvio.tcl", "read_dvio", 2),
                 ("pds", "hw-gt-debug", "hsst_scan.tcl", "hsst_start_scan", 1),
                 ("lattice", "ipi-assembler", "connect_interfaces.tcl", "connect_interfaces", 2),
                 ("libero", "ipi-assembler", "connect_design.tcl", "connect_design_pins", 3))
        for vendor, role, filename, proc, arity in cases:
            with self.subTest(vendor=vendor, role=role):
                script = f"if {{[catch {{source scripts/{filename}; llength [info args {proc}]}} count]}} {{exit 1}}\n"
                script += f"if {{$count != {arity}}} {{exit 2}}\nexit 0\n"
                result = subprocess.run([shell], cwd=skill(vendor, role), input=script,
                                        text=True, capture_output=True, timeout=10)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_lse_launcher_fails_before_scanning_an_invalid_project(self):
        root = skill("lattice", "rtl-lint")
        with tempfile.TemporaryDirectory() as stage:
            log = Path(stage) / "lse.log"
            self.command(root, "scripts/run_lse_drc.py", Path(stage) / "missing.prj", "--log", log, success=False)
            self.assertFalse(log.exists())

    def test_pds_reference_requires_both_implementation_files(self):
        root = skill("pds", "ced-configurator")
        with tempfile.TemporaryDirectory() as stage:
            output = Path(stage)
            shutil.copy(root / "examples/result/reference.idf", output)
            cmd = ["scripts/check_reference_variant.py", "examples/expected.json", output,
                   "--project", "reference.pds", "--constraints", "board.fdc"]
            self.assertIn("reference.pds", self.command(root, *cmd, success=False).stdout)
            (output / "reference.pds").write_bytes(b"presence check fixture")
            self.assertIn("board.fdc", self.command(root, *cmd, success=False).stdout)
            (output / "board.fdc").write_text("create_clock -period 10 [get_ports clk]")
            observed = json.loads(self.command(root, *cmd).stdout)
            self.assertCountEqual(observed["implementation_files"], ("reference.pds", "board.fdc"))

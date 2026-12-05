"""Run the README design against independent cycle expectations."""
import tempfile
import unittest
from pathlib import Path

from verilog_generator.formatting.render import format_file
from verilog_generator.checks.design import review
from verilog_generator.verification.simulate import verify


class PacketMeter(unittest.TestCase):
    def test_published_rtl_before_and_after_format(self):
        root = Path(__file__).resolve().parents[2]
        dut = root / "assets/examples/readme/axis_packet_meter.v"
        bench = root / "skills/readable-verilog-verify/examples/tb_axis_packet_meter.v"
        comments = review([dut, bench], [], comment_files=[bench], hardware=False, testbench_comments_only=True)
        self.assertTrue(comments["comments_passed"], comments["findings"])
        with tempfile.TemporaryDirectory() as directory:
            formatted = Path(directory, dut.name)
            formatted.write_bytes(dut.read_bytes())
            format_file(formatted, write=True)
            for path in (dut, formatted):
                with self.subTest(source=path):
                    report = verify([path, bench], "tb_axis_packet_meter", [], True, 15, "METER_PASS", "METER_FAIL")
                    self.assertTrue(report["passed"], report)
                    output = report["stages"][-1]["stdout"]
                    self.assertNotIn("METER_FAIL", output)
                    self.assertIn("METER_PASS", output.splitlines())
                    self.assertIn("checks=14", output.splitlines())
            damaged = Path(directory, bench.name)
            text = bench.read_text(encoding="utf8")
            self.assertIn("check_outputs(0, 0);", text)
            damaged.write_text(text.replace("check_outputs(0, 0);", "check_outputs(1, 0);", 1), encoding="utf8")
            failed = verify([dut, damaged], "tb_axis_packet_meter", [], True, 15, "METER_PASS", "METER_FAIL")
            self.assertEqual(failed["self_check"], {"pass_seen": False, "fail_seen": True})
            self.assertEqual(failed["stages"][-1]["returncode"], 1)

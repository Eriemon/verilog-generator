"""Run the README design against independent cycle expectations."""
import tempfile
import unittest
from pathlib import Path

from verilog_generator.formatting.render import format_file
from verilog_generator.verification.simulate import verify


class PacketMeter(unittest.TestCase):
    def test_published_rtl_before_and_after_format(self):
        root = Path(__file__).resolve().parents[2]
        dut = root / "assets/examples/readme/axis_packet_meter.v"
        bench = root / "skills/readable-verilog-verify/examples/tb_axis_packet_meter.v"
        with tempfile.TemporaryDirectory() as directory:
            formatted = Path(directory, dut.name)
            formatted.write_bytes(dut.read_bytes())
            format_file(formatted, write=True)
            for path in (dut, formatted):
                with self.subTest(source=path):
                    report = verify([path, bench], "tb_axis_packet_meter", [], True, 15)
                    self.assertTrue(report["passed"], report)
                    output = report["stages"][-1]["stdout"]
                    self.assertNotIn("METER_FAIL", output)
                    self.assertIn("METER_PASS checks=14", output)

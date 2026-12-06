"""Check device selection, full local manual delivery, and a real primitive timing example."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree

from verilog_generator.devices.catalog import lookup
from verilog_generator.dispatch import assign_skills


class ResourceGuides(unittest.TestCase):
    def test_bundled_eda_catalog_matches_distributed_skills(self):
        from tools.install_suite import checks

        root = Path(__file__).resolve().parents[2] / "skills"
        catalog = root / "readable-verilog-fpga/references/bundled-eda-skills.md"
        names = re.findall(r"^\| [^|]+ \| `([\w-]+)` \|$", catalog.read_text(encoding="utf-8"), re.M)
        self.assertCountEqual(names, list(checks["VENDOR_GROUPS"]))
        for name in names:
            entry = checks["skill_directory"](root, name) / "SKILL.md"
            self.assertIn(f"name: {name}\n", entry.read_text(encoding="utf-8"))

    def test_all_family_resource_rows_deliver_existing_manuals(self):
        vendors = lookup()["available"]
        self.assertEqual(set(vendors), {"xilinx", "altera", "pangomicro", "anlogic", "gowin",
                                        "hercules", "elitestek", "ehiway", "lattice", "microsemi"})
        for vendor in vendors:
            for family in lookup(vendor)["available"]:
                profile = lookup(vendor, family)
                family_root = Path(profile["reference"]).parent
                delivered = set()
                self.assertTrue(profile["resources"])
                self.assertTrue(profile["sources"])
                for resource in profile["resources"]:
                    with self.subTest(vendor=vendor, family=family, resource=resource):
                        selected = lookup(vendor, family, resource=resource)
                        self.assertEqual(list(selected["resources"]), [resource])
                        self.assertTrue(selected["guides"])
                        for guide in selected["guides"]:
                            path = Path(guide["path"])
                            delivered.add(path)
                            self.assertEqual(path.parent.parent, Path(profile["reference"]).parent)
                            self.assertEqual(path.parent.parent.parent.name, vendor)
                            if resource == "xpm":
                                self.assertTrue(path.name.startswith("XPM_"))
                                self.assertIn(path.parent.name, ("cdc", "bram", "fifo"))
                            elif resource in ("io", "cdc"):
                                related = {"io": ("io", "ddio", "serdes"), "cdc": ("cdc", "fifo", "register")}
                                self.assertIn(path.parent.name, related[resource])
                            else:
                                self.assertEqual(path.parent.name, "bram" if resource == "ram" else resource)
                            self.assertEqual(guide["markdown"], path.read_text(encoding="utf-8"))
                            self.assertIn("## 输入与预期", guide["markdown"])
                            self.assertIn("```verilog", guide["markdown"])
                            before_example = guide["markdown"].split("```verilog", 1)[0]
                            sections = re.findall(r"^## 用途[ \t]*\n(.*?)(?=^## |\Z)", before_example, re.M | re.S)
                            self.assertEqual(len(sections), 1, path)
                            self.assertTrue(sections[0].strip(), path)
                            svg_names = re.findall(r"!\[[^\]]*\]\(([^)]+\.svg)\)", guide["markdown"])
                            self.assertTrue(svg_names, path)
                            for filename in svg_names:
                                self.assertEqual(Path(filename).name, filename)
                                svg = path.with_name(filename)
                                wave = svg.with_suffix(".json")
                                self.assertIn(f"({wave.name})", guide["markdown"])
                                self.assertTrue(json.loads(wave.read_bytes())["signal"])
                                self.assertEqual(ElementTree.parse(svg).getroot().get("class"), "WaveDrom")
                            for block in re.findall(r"```verilog\n(.*?)\n```", guide["markdown"], re.S):
                                self.assertRegex(block, r"(?m)^module \w+\s*\(")
                                self.assertTrue(block.rstrip().endswith("endmodule"))
                                parameters = False
                                for line in block.splitlines():
                                    code, _, comment = line.partition("//")
                                    if re.search(r"#\(\s*$", code):
                                        parameters = True
                                    if code.lstrip().startswith(")"):
                                        parameters = False
                                    bindings = re.findall(r"\.\w+\s*\(", code)
                                    if bindings:
                                        self.assertEqual(len(bindings), 1, line)
                                        self.assertTrue(code.lstrip().startswith("."), line)
                                        self.assertRegex(comment.strip(), r"^参数，.+" if parameters else r"^\d+ 位，.+")
                self.assertEqual(delivered, set(family_root.glob("*/*.md")), profile["family"])

    def test_real_parts_aliases_and_conflicts(self):
        for part, vendor, family in [
                ("xc7a35tcpg236-1", "xilinx", "Artix-7"), ("XCZU7EV-2FFVC1156", "xilinx", "Zynq UltraScale+ MPSoC"),
                ("5CSEMA5F31C6", "altera", "Cyclone V"), ("PG2L100H", "pangomicro", "Logos2"),
                ("EG4S20BG256", "anlogic", "SALEAGLE EG4"), ("GW5AST-LV138", "gowin", "GW5AST"),
                ("H7P20N0V324", "hercules", "HME-H7"), ("Ti375", "elitestek", "Titanium"),
                ("EQ6HL45LL-2CSG324G", "ehiway", "EQ6HL45"), ("LFE5UM5G-85F", "lattice", "ECP5UM5G"),
                ("MPFS250T", "microsemi", "PolarFire SoC")]:
            with self.subTest(part=part):
                hit = lookup(part=part, detail=False)
                self.assertEqual((hit["vendor"], hit["family"]), (vendor, family))
                self.assertNotIn("guides", hit)
        self.assertEqual(lookup("AMD", "7 Series")["status"], "ambiguous_target")
        self.assertFalse(lookup("AMD", "Artix-7", "xc7k325t")["passed"])
        self.assertFalse(lookup("Lattice", "ECP5-5G", "LFE5U-25F")["passed"])
        self.assertFalse(lookup(part="unknown-device")["passed"])
        self.assertFalse(lookup("AMD", resource="unknown-resource")["passed"])
        self.assertEqual(lookup("Intel FPGA", "cyclone-v", resource="BRAM")["vendor"], "altera")

    def test_dispatch_and_cli_return_the_same_target(self):
        stage = {"status": "write_rtl", "next_skill": "readable-verilog-rtl-implement",
                 "implementation_target": {"kind": "fpga", "vendor": "紫光同创", "part": "PG2L100H"}}
        route = assign_skills(stage)["fpga_reference"]
        cmd = [sys.executable, "-m", "verilog_generator", "fpga", "--part", "PG2L100H", "--resource", "fifo"]
        result = json.loads(subprocess.check_output(cmd))
        self.assertEqual((route["reference"], route["family"]), (result["reference"], "Logos2"))
        self.assertEqual(result["guides"][0]["scope"], "pangomicro")
        self.assertIn(".USE_EMPTY(1)", result["guides"][0]["markdown"])
        missing = {**stage, "implementation_target": {"kind": "asic"}}
        missing.pop("fpga_reference")
        self.assertNotIn("fpga_reference", assign_skills(missing))

    def test_receive_transmit_pairs_and_family_macros(self):
        for part, pair in [
                ("XC7A35T", ("ISERDESE2", "OSERDESE2")), ("XCKU5P", ("ISERDESE3", "OSERDESE3")),
                ("PGL22G", ("GTP_ISERDES", "GTP_OSERDES")),
                ("PG2L100H", ("GTP_ISERDES_E2", "GTP_OSERDES_E2")),
                ("PG2T390H", ("GTP_ISERDES_E2", "GTP_OSERDES_E2")),
                ("GW2A-LV18", ("IDES8", "OSER8"))]:
            with self.subTest(part=part):
                names = {Path(g["path"]).stem for g in lookup(part=part, resource="serdes")["guides"]}
                self.assertTrue(set(pair).issubset(names))
        xpm = lookup(part="XC7A35T", resource="xpm")
        self.assertTrue({"XPM_MEMORY_SDPRAM", "XPM_FIFO_SYNC", "XPM_CDC_HANDSHAKE"}.issubset(
            {Path(g["path"]).stem for g in xpm["guides"]}))
        self.assertEqual(lookup(part="PGL22G", resource="xpm")["status"], "resource_not_catalogued")
        self.assertEqual(Path(lookup(part="PGL22G", resource="fifo")["guides"][0]["path"]).stem, "GTP_FIFO18K")

    def test_titan2_resource_queries_deliver_named_instances(self):
        for category, names in {
                "ram": ("GTP_DRM18K_E1", "GTP_DRM36K_E1"), "lutram": ("GTP_RAM32X2DP",),
                "io": ("GTP_IOBUFDS",), "ddio": ("GTP_IDDR_E1", "GTP_ODDR_E1"),
                "clock": ("GTP_GPLL", "GTP_PPLL", "GTP_CLKBUFGCE"),
                "cdc": ("GTP_DFF",), "iodelay": ("GTP_IODELAY_E2",), "carry": ("GTP_LUT6CARRY",),
                "transceiver": ("GTP_HSSTHP_BUFDS",), "serdes": ("GTP_ISERDES_E2", "GTP_OSERDES_E2"),
                "fifo": ("GTP_FIFO36K_E1",), "lut": ("GTP_LUT8",)}.items():
            with self.subTest(category=category):
                guides = lookup(part="PG2T390H", resource=category)["guides"]
                by_name = {Path(g["path"]).stem: g["markdown"] for g in guides}
                for name in names:
                    code = re.search(r"```verilog\n(.*?)\n```", by_name[name], re.S)[1]
                    self.assertRegex(code, rf"(?m)^\s*{name}\s+(?:#\(|\w+\s*\()")

    def test_special_resources_follow_the_selected_family(self):
        for vendor, family, query, expected in [
                ("lattice", "iCE40 UltraPlus", "spram", "SB_SPRAM256KA"),
                ("lattice", "iCE40 HX", "spram", None),
                ("lattice", "ECP5UM", "收发器", "EXTREFB"),
                ("lattice", "ECP5U", "收发器", None),
                ("altera", "MAX 10", "芯片ID", "unique-chip-id"),
                ("altera", "Cyclone V", "芯片ID", None),
                ("xilinx", "Spartan-7", "transceiver", None),
                ("elitestek", "Trion", "DSP", "EFX_MULT"),
                ("microsemi", "PolarFire", "μSRAM", "RAM64x12"),
                ("xilinx", "Virtex UltraScale+", "UltraRAM", "URAM288_BASE"),
                ("xilinx", "Virtex-7", "UltraRAM", None)]:
            with self.subTest(family=family, query=query):
                result = lookup(vendor, family, resource=query)
                if expected:
                    self.assertIn(expected, {Path(g["path"]).stem for g in result["guides"]})
                else:
                    self.assertEqual(result["status"], "resource_not_catalogued")

    @unittest.skipUnless(os.environ.get("RVG_PDS_SIMLIB") and shutil.which("iverilog") and shutil.which("vvp"),
                         "requires the PDS simulation library and Icarus")
    def test_pango_lut_truth_table(self):
        library = Path(os.environ["RVG_PDS_SIMLIB"])
        guide = next(g for g in lookup(part="PGL22G", resource="lut")["guides"]
                     if Path(g["path"]).stem == "GTP_LUT4")
        instance = re.search(r"```verilog\n(.*?)\n```", guide["markdown"], re.S)[1]
        with tempfile.TemporaryDirectory() as directory:
            tb = Path(directory) / "tb.v"
            tb.write_text(instance + """
module tb;
reg [3:0] key_bits;
wire hit;
integer i;
gtp_lut4_example dut(.i_key_bits(key_bits), .o_lut_result(hit));
initial begin
    for (i = 0; i < 16; i = i + 1) begin
        key_bits = i;
        #1;
        if (hit !== (i == 11)) $fatal(1, "incorrect LUT[%d]", i);
    end
    $display("LUT_PASS"); $finish;
end
endmodule
""", encoding="utf-8")
            image = tb.with_suffix(".vvp")
            subprocess.run(["iverilog", "-g2012", "-s", "tb", "-y", library, "-Y", ".v",
                            "-o", image, tb], check=True)
            self.assertIn("LUT_PASS", subprocess.check_output(["vvp", image], text=True, timeout=20))

    @unittest.skipUnless(os.environ.get("RVG_PDS_SIMLIB") and shutil.which("iverilog") and shutil.which("vvp"),
                         "requires the PDS simulation library and Icarus")
    def test_documented_pango_fifo_transfers_two_words(self):
        for part, primitive in [("PGL22G", "GTP_FIFO18K"), ("PG2L100H", "GTP_FIFO18K_E1"),
                                ("PG2T390H", "GTP_FIFO36K_E1")]:
            with self.subTest(part=part, primitive=primitive):
                self.check_pango_fifo(part, primitive)

    @unittest.skipUnless(os.environ.get("RVG_PDS_SIMLIB") and shutil.which("iverilog") and shutil.which("vvp"),
                         "requires the PDS simulation library and Icarus")
    def test_documented_drm_address_and_lane_mapping(self):
        library = Path(os.environ["RVG_PDS_SIMLIB"])
        for part, primitive, width in [("PGL22G", "GTP_DRM18K", 10), ("PG2L100H", "GTP_DRM36K_E1", 11),
                                       ("PG2T390H", "GTP_DRM18K_E1", 10), ("PG2T390H", "GTP_DRM36K_E1", 11)]:
            with self.subTest(part=part), tempfile.TemporaryDirectory() as directory:
                guide = next(g for g in lookup(part=part, resource="ram")["guides"]
                             if Path(g["path"]).stem == primitive)
                module = re.search(r"```verilog\n(.*?)\n```", guide["markdown"], re.S)[1]
                bench = """`timescale 1ns/1ps
module tb;
    reg clk=0, en_a=0, en_b=0, reset=0;
    reg [1:0] we=0;
    reg [WIDTH-1:0] a_addr=0, b_addr=0;
    reg [17:0] din=0;
    wire [17:0] q;
    always #5 clk = ~clk;
    GTP_GRS GRS_INST(.GRS_N(1'b1));
    TOP dut(.i_clk(clk), .i_en_a(en_a), .i_en_b(en_b), .i_write_enable(we),
            .i_a_addr(a_addr), .i_b_addr(b_addr), .i_write_data(din), .i_reset(reset), .o_read_data(q));
    task write_word(input [WIDTH-1:0] addr, input [1:0] lanes, input [17:0] data);
        @(negedge clk); en_a=1; en_b=0; a_addr=addr; we=lanes; din=data;
    endtask
    task read_word(input [WIDTH-1:0] addr, input [17:0] expected);
        @(negedge clk); en_a=0; en_b=1; b_addr=addr; we=0;
        @(posedge clk); #2;
        if (q !== expected) $fatal(1,"addr=%h q=%h expected=%h", addr,q,expected);
    endtask
    initial begin
        repeat (5) @(negedge clk);
        write_word(0,3,18'h12345);
        write_word(1,3,18'h2AAAA);
        write_word(2,3,18'h00003);
        write_word((1<<(WIDTH-1)),3,18'h3FFFF);
        read_word(2,3);
        read_word(1,18'h2AAAA);
        read_word(0,18'h12345);
        read_word((1<<(WIDTH-1)),18'h3FFFF);
        write_word(0,1,18'h00055);
        read_word(0,18'h12255);
        write_word(0,2,18'h3FE00);
        read_word(0,18'h3FE55);
        $display("DRM_PASS"); $finish;
    end
endmodule
""".replace("WIDTH", str(width)).replace("TOP", primitive.lower() + "_example")
                tb = Path(directory) / "tb.v"
                image = tb.with_suffix(".vvp")
                tb.write_text(bench + module, encoding="utf-8")
                subprocess.run(["iverilog", "-g2012", "-s", "tb", "-o", image, tb,
                                library / (primitive + ".v"), library / "GTP_GRS.v"], check=True)
                self.assertIn("DRM_PASS", subprocess.check_output(["vvp", image], text=True, timeout=20))

    def check_pango_fifo(self, part, primitive):
        library = Path(os.environ["RVG_PDS_SIMLIB"])
        guide = next(g["markdown"] for g in lookup(part=part, resource="fifo")["guides"]
                     if Path(g["path"]).stem == primitive)
        instance = re.search(r"```verilog\n(.*?)\n```", guide, re.S)[1]
        with tempfile.TemporaryDirectory() as directory:
            tb = Path(directory) / "tb.v"
            tb.write_text("""`timescale 1ns/1ps
""" + instance + """
module tb;
reg wclk=0, rclk=0, reset=0, wr_req=0, rd_req=0;
reg [7:0] wr_data=0;
wire full, empty;
wire [7:0] rd_data;
always #5 wclk=~wclk;
always #7 rclk=~rclk;
GTP_GRS GRS_INST(.GRS_N(1'b1));
""" + primitive.lower() + """_example dut(.i_wclk(wclk), .i_rclk(rclk), .i_wr_req(wr_req), .i_rd_req(rd_req), .i_reset(reset),
                .i_wr_data(wr_data), .o_full(full), .o_empty(empty), .o_rd_data(rd_data));
initial begin
    #2; reset=1; #70; reset=0;
    repeat (5) @(negedge wclk);
    wr_req=1; wr_data=8'hA5;
    @(negedge wclk); wr_data=8'h3C;
    @(negedge wclk); wr_req=0;
    wait (empty === 0);
    repeat (4) @(negedge rclk);
    rd_req=1;
    @(posedge rclk); #1; if (rd_data !== 8'hA5) $fatal;
    @(posedge rclk); #1; if (rd_data !== 8'h3C) $fatal;
    $display("FIFO_PASS"); $finish;
end
initial #10000 $fatal(1, "timeout");
endmodule
""", encoding="utf-8")
            image = tb.with_suffix(".vvp")
            subprocess.run(["iverilog", "-g2012", "-s", "tb", "-o", image, tb,
                            library / (primitive + ".v"), library / "GTP_GRS.v"], check=True)
            self.assertIn("FIFO_PASS", subprocess.check_output(["vvp", image], text=True, timeout=20))

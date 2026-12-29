"""协议选择、桥接与规格驱动的协作路由。"""
import json
import re
from pathlib import Path
import tempfile
import unittest

from verilog_generator.interfaces.catalog import profiles
from verilog_generator.dispatch import dispatch
from verilog_generator.specs.specification import load_spec, write_specs
from verilog_generator.verification.simulate import verify


class BusContract(unittest.TestCase):
    def test_protocol_mentions_select_the_complete_variant_per_occurrence(self):
        for text, expected in (("设计 AXI4-Stream 接口", {"AXI4-Stream"}),
                               ("设计 AXI4_Stream 接口", {"AXI4-Stream"}),
                               ("AXI4Lite 寄存器", {"AXI4-Lite"}),
                               ("AXI4-Stream 转 AXI4-Lite", {"AXI4-Stream", "AXI4-Lite"}),
                               ("AXI4 to AXI4-Lite", {"AXI4", "AXI4-Lite"}),
                               ("can you implement a counter", set())):
            with self.subTest(text=text):
                self.assertEqual({p["protocol"] for p in profiles([], context=text)["profiles"]}, expected)

    def test_uart_goal_loads_bus_before_spec_questions_and_rtl(self):
        from verilog_generator.dispatch import assign_skills
        from verilog_generator.orchestration import next_action
        from verilog_generator.specs.specification import interface_summary

        bus = "../readable-verilog-bus/SKILL.md"
        with tempfile.TemporaryDirectory() as folder:
            start = dispatch(Path(folder), goal="设计一个UART收发模块")
            contracts = start["bus_contracts"]
            self.assertEqual(contracts["mentioned"], ["UART"])
            self.assertEqual(contracts["selected"], [])
            self.assertEqual(contracts["port_prefixes"]["UART"], "uart")
            self.assertTrue(Path(contracts["references"]["UART"]).is_file())
            self.assertIn(bus, start["next_action"]["required_entries"])
            for skill, status in (("rtl-implement", "write_rtl"), ("edit", "repair_interface")):
                stage = assign_skills({"status": status, "next_skill": f"readable-verilog-{skill}", "bus_contracts": contracts})
                self.assertIn(bus, next_action(stage, {})["required_entries"])
        ports = [{"name": "rx_data", "direction": "output", "width": 8},
                 {"name": "i_uart_rx_serial", "direction": "input", "width": 1}]
        review = interface_summary({"receiver": ({"bus_interfaces": [{"protocol": "UART"}]}, ports)})
        self.assertEqual(review[0]["ports"][0]["suggested_protocol_name"], "o_uart_rx_data")
        self.assertNotIn("suggested_protocol_name", review[0]["ports"][1])

    def test_requested_protocol_spellings(self):
        names = ["OCP", "OPB", "NoC", "XAUI", "XLAUI", "CAUI", "USB2.0", "USB3.0",
                 "TDM", "Camera Link", "PowerLink", "Profibus-DP", "Modbus-RTU", "CAUI-10", "CAUI-4"]
        result = profiles(names)
        self.assertTrue(result["passed"], result)
        self.assertEqual([p["protocol"] for p in result["profiles"]],
                         names[:6] + ["USB2", "USB3.0", "TDM", "Camera-Link", "POWERLINK",
                                      "PROFIBUS-DP", "Modbus-RTU", "CAUI-10", "CAUI-4"])

    def test_generated_memory_configurations(self):
        configs = [("DDR2", "mig_ddr2", 70, "ddr2_dq", "inout", 16),
                   ("DDR3", "mig_ddr3", 72, "device_temp", "output", 12),
                   ("DDR3", "mig_native3", 40, "app_wdf_mask", "input", 16),
                   ("DDR4", "ddr4_user", 35, "c0_ddr4_app_wdf_mask", "input", 8),
                   ("DDR4", "ddr4_axi", 60, "c0_ddr4_s_axi_wdata", "input", 64)]
        for protocol, module, size, pin, direction, bits in configs:
            with self.subTest(module=module):
                detail = profiles([protocol])["profiles"][0]["detail"]
                section = detail.split("\n### " + module + "：")[1].split("\n### ")[0]
                rows = re.findall(r"^\| `(\w+)` \| (input|inout|output) \| (\d+) \|", section, re.M)
                self.assertEqual(len({r[0] for r in rows}), size)
                self.assertIn((pin, direction, str(bits)), rows)

    def test_parameterized_instance_and_template_connections(self):
        from verilog_generator.interfaces.ports import inspect_ports

        with tempfile.TemporaryDirectory() as folder:
            wrapper = Path(folder, "design.sv")
            wrapper.write_text("module channel #(parameter W=8)(input logic [W-1:0] d, output logic q, busy); "
                               "endmodule\nmodule board; channel #(.W(13)) u(); endmodule")
            template = Path(folder, "channel.veo")
            template.write_text("channel #(.W(13)) a(.d(payload), .q());")
            result = inspect_ports([wrapper], "board", "board.u", veo=template)
            self.assertEqual(result["ports"][0]["bits"], 13)
            self.assertEqual(result["template"], {"count": 2, "only_in_wrapper": ["busy"],
                                                 "only_in_template": [], "explicitly_open": ["q"]})
            template.write_text("channel a(.typo(x));")
            self.assertFalse(inspect_ports([wrapper], "board", "board.u", veo=template)["passed"])
            template.write_text("unknown a(.d(payload));")
            with self.assertRaises(ValueError):
                inspect_ports([wrapper], "board", "board.u", veo=template)

    def test_storage_camera_fabric_and_field_protocol_selection(self):
        names = ["Flash","DDR3","DDR2","DDR4","HBM","SSD","SFP","MIPI","BT.1120","BT.656","DVP",
                 "MIPI CSI-2","DSI","TileLink","PLB","JTAG","SDIO","eMMC","Serial RapidIO","Aurora",
                 "SWD","Jlink","LIN","CAN FD","IIS","ARINC","I3C","FlexRay","SENT","PMBus","LPC",
                 "CXL","1-Wire","PS/2"]
        result = profiles(names)
        self.assertTrue(result["passed"], result["needs_specification"])
        selected = {r["protocol"] for r in result["profiles"]}
        self.assertEqual(len(selected),len(names))
        self.assertTrue({"CAN-FD","I2S","J-Link","PS2","SRIO","BT1120","BT656"} <= selected)
        for chain in (["SSD","NVMe","PCIe"],["MIPI","CSI-2","D-PHY","Video"],["J-Link","SWD"]):
            with tempfile.TemporaryDirectory() as tmp:
                self.assertEqual(dispatch(Path(tmp), protocols=chain)["bus_contracts"]["selected"],chain)

    def test_bt656_timing_reference_and_protection(self):
        entry = profiles(["BT.656"])["profiles"][0]
        design = re.search(r"```verilog\n(.*?)\n```",entry["detail"],re.S)[1]
        with tempfile.TemporaryDirectory() as tmp:
            rtl,tb = Path(tmp,"detector.v"),Path(tmp,"bench.v")
            rtl.write_text(design,encoding="utf8")
            bench = """module bench;
reg clk,rst;reg [7:0] d;wire valid;wire [2:0] fvh;
bt656_timing_detector dut(clk,rst,d,valid,fvh);
task sample;input [7:0] x;input ok;input [2:0] bits;
begin d=x; #2; clk=1; #1;
if(valid!==ok || (ok && fvh!==bits)) $display("TRS_FAIL %h",x);
clk=0; #1;end endtask
initial begin clk=0; rst=1;sample(0,0,0);rst=0;
"""
            for fvh,code in enumerate((0x80,0x9d,0xab,0xb6,0xc7,0xda,0xec,0xf1)):
                for xy,ok in ((code,1),(code ^ 1,0)):
                    bench += f"sample(255,0,0);sample(0,0,0);sample(0,0,0);sample({xy},{ok},{fvh});\n"
            tb.write_text(bench+'sample(128,0,0);$display("TRS_PASS");$finish;end endmodule')
            result=verify([rtl,tb],"bench",[],True,10,"TRS_PASS","TRS_FAIL")
            self.assertTrue(result["passed"],result)

    def test_industrial_stack_and_sampling_routes(self):
        request = ["UDP","TCP","IEEE 1588","Modbus","Modbus RTU","Modbus-ASCII","Modbus/TCP",
                   "EtherCAT","PROFINET IO","PROFIBUS DP","EtherNet/IP","CANopen","IOLink","SSI","BiSS C",
                   "AD/DA","A/D","D/A","CMOS-ADC","CMOS-DAC","SPI-ADC","SPI-DAC","ADC-LVDS","DAC-LVDS",
                   "JESD204","JESD204-B","JESD204-C","数字信号处理","I/Q","TDM-Audio","PDM","Wired HART"]
        result = profiles(request)
        self.assertTrue(result["passed"],result["needs_specification"])
        self.assertEqual(len(result["profiles"]),len(request))
        with tempfile.TemporaryDirectory() as tmp:
            step = dispatch(Path(tmp),protocols=["Modbus/TCP","TCP","GMII"])
            self.assertEqual(step["bus_contracts"]["selected"],["Modbus-TCP","TCP","GMII"])
            self.assertEqual(step["next_skill"],"readable-verilog-spec")

    def test_modbus_examples_decode_to_same_read(self):
        pages = {p["protocol"]:p["detail"] for p in profiles(["Modbus-RTU","Modbus-ASCII","Modbus-TCP"])["profiles"]}
        raw = re.search(r"([0-9A-F]{2}(?: [0-9A-F]{2}){5}) 的 CRC 在线顺序为 ([0-9A-F]{2} [0-9A-F]{2})",
                        pages["Modbus-RTU"])
        request = bytes.fromhex(raw[1])
        crc = 0xffff
        for byte in request:
            crc ^= byte
            for _ in range(8):
                crc = (crc >> 1) ^ (0xa001 if crc & 1 else 0)
        self.assertEqual(crc.to_bytes(2,"little"),bytes.fromhex(raw[2]))
        ascii_adu = bytes.fromhex(re.search(r":([A-F0-9]{14})",pages["Modbus-ASCII"])[1])
        self.assertEqual(ascii_adu[:-1],request)
        self.assertEqual(sum(ascii_adu) % 256,0)
        tcp = bytes.fromhex(re.search(r"12 34(?: [0-9A-F]{2}){10}",pages["Modbus-TCP"])[0])
        self.assertEqual(tcp[6:],request)
        self.assertEqual(int.from_bytes(tcp[4:6],"big"),len(tcp)-6)

    def test_published_adc_capture_coding_and_valid(self):
        detail = profiles(["ADC"])["profiles"][0]["detail"]
        design = re.search(r"```verilog\n(.*?)\n```",detail,re.S)[1]
        with tempfile.TemporaryDirectory() as tmp:
            rtl, tb = Path(tmp,"capture.v"), Path(tmp,"bench.v")
            rtl.write_text(design,encoding="utf8")
            tb.write_text("""module bench;
reg clk,v; reg [13:0] a; reg [15:0] b;
wire signed [13:0] ya; wire signed [15:0] yb; wire va,vb;
adc_sample_capture u(clk,v,a,ya,va);
adc_sample_capture #(.C_SAMPLE_BITS(16)) u16(clk,v,b,yb,vb);
task sample;
input valid;input [13:0] da;input [15:0] db;input integer ea,eb;
begin v=valid;a=da;b=db;#2;clk=1;#1;
if(va!==valid || vb!==valid || $signed(ya)!==ea || $signed(yb)!==eb) $display("ADC_FAIL sample");
clk=0;#1;end endtask
initial begin clk=0;
sample(1,14'h0000,16'h0000,-8192,-32768);
sample(1,14'h2000,16'h8000,0,0);
sample(1,14'h3fff,16'hffff,8191,32767);
sample(0,14'h0000,16'h0000,8191,32767);
sample(1,14'h1fff,16'h7fff,-1,-1);
$display("ADC_PASS");$finish;end endmodule""")
            result = verify([rtl,tb],"bench",[],True,10,"ADC_PASS","ADC_FAIL")
            self.assertTrue(result["passed"],result)

    def test_display_transmitter_board_declarations(self):
        from pyslang import ast, syntax
        examples = profiles(["HDMI","DP","eDP"])["profiles"]
        compilation = ast.Compilation()
        for page in examples:
            header = re.search(r"```verilog\n(.*?)\n```",page["detail"],re.S)[1]
            compilation.addSyntaxTree(syntax.SyntaxTree.fromText(header+"\nendmodule\n"))
        compilation.addSyntaxTree(syntax.SyntaxTree.fromText(
            "module board; hdmi_tmds_tx_top h(); hdmi_tmds_tx_top #(.C_PPC(2)) h2(); "
            "dp_source_phy_top d(); edp_panel_phy_top e(); endmodule"))
        instances = {}
        def visit(n):
            if isinstance(n,ast.InstanceSymbol):
                instances[n.hierarchicalPath] = {p.name:(p.direction.name,p.type.bitWidth) for p in n.body.portList}
        compilation.getRoot().visit(visit)
        self.assertFalse(any(d.isError() for d in compilation.getAllDiagnostics()))
        for instance, pixels in (("board.h",24),("board.h2",48)):
            ports = instances[instance]
            self.assertEqual(ports["i_hdmi_data"], ("In",pixels))
            for side in ("p","n"):
                self.assertEqual(ports["o_hdmi_tx_"+side], ("Out",3))
                self.assertEqual(ports["o_hdmi_clk_"+side], ("Out",1))
            for wire in ("scl","sda"):
                self.assertEqual(ports["io_hdmi_ddc_"+wire], ("InOut",1))
            self.assertEqual(ports["i_hdmi_hpd"], ("In",1))
            self.assertEqual(ports["o_hdmi_rstn"], ("Out",1))
        for instance, prefix, lanes in (("board.d","dp",4),("board.e","edp",2)):
            ports = instances[instance]
            for side in ("p","n"):
                self.assertEqual(ports[f"o_{prefix}_tx_{side}"], ("Out",lanes))
                self.assertEqual(ports[f"io_{prefix}_aux_{side}"], ("InOut",1))
                self.assertEqual(ports[f"i_{prefix}_refclk_{side}"], ("In",1))
                self.assertNotIn(f"o_{prefix}_clk_{side}", ports)
            self.assertEqual(ports[f"i_{prefix}_hpd"], ("In",1))

    def test_video_and_host_links_select_specific_endpoints(self):
        result = profiles(["Native Video", "HDMI", "DP", "eDP", "VByone", "VGA", "SDI", "12G-SDI",
                           "USB", "USB2.0", "USB3.x", "FT232", "FT232RL", "FT232H", "FT2232",
                           "FT2232D", "FT2232H", "QSFP", "QSFP+", "QSFP28", "PCI Express"])
        self.assertTrue(result["passed"], result["needs_specification"])
        self.assertEqual([p["protocol"] for p in result["profiles"]],
                         ["Video", "HDMI", "DisplayPort", "eDP", "V-by-One-HS", "VGA", "SDI", "12G-SDI",
                          "USB", "USB2", "USB3", "FT232", "FT232R", "FT232H", "FT2232", "FT2232D",
                          "FT2232H", "QSFP", "QSFP+", "QSFP28", "PCIe"])
        with tempfile.TemporaryDirectory() as tmp:
            task = dispatch(Path(tmp), protocols=["Video","HDMI"])
            self.assertEqual(task["bus_contracts"]["port_prefixes"], {"Video":"video","HDMI":"hdmi"})

    def test_published_video_register_latency_blanking_and_width(self):
        entry = profiles(["Video"])["profiles"][0]
        pins = {"i_video_clk", *(f"{direction}_video_{signal}" for direction in ("i","o")
                                  for signal in ("hsync","vsync","vde","data"))}
        wave = json.loads(Path(entry["reference"]).with_name("video-pipeline.json").read_text())
        self.assertEqual({row["name"] for row in wave["signal"] if row}, pins)
        traces = {}
        for lane in wave["signal"]:
            if not lane or lane["name"] == "i_video_clk":
                continue
            values, labels = [], iter(lane.get("data", []))
            for ch in lane["wave"]:
                if ch == "=":
                    values.append(int(next(labels), 16))
                elif ch == ".":
                    values.append(values[-1])
                else:
                    values.append(None if ch == "x" else int(ch))
            traces[lane["name"]] = values
        for pin in ("hsync", "vsync", "vde", "data"):
            inputs = traces["i_video_" + pin][:-1]
            if pin == "data":
                inputs = [value if enable else 0 for value, enable in zip(inputs, traces["i_video_vde"])]
            self.assertEqual(traces["o_video_" + pin], [None, *inputs])
        design = re.search(r"```verilog\n(.*?)\n```", entry["detail"], re.S)[1]
        self.assertEqual(set(re.findall(r"\b[io]_video_\w+",design)),pins)
        with tempfile.TemporaryDirectory() as tmp:
            rtl, tb = Path(tmp,"stage.v"), Path(tmp,"bench.v")
            rtl.write_text(design,encoding="utf8")
            tb.write_text("""module bench;
reg clk,h,v,de; reg [59:0] data;
wire h1,v1,e1,h2,v2,e2; wire [23:0] q1; wire [59:0] q2;
video_pixel_register a(clk,h,v,de,data[23:0],h1,v1,e1,q1);
video_pixel_register #(.C_BITS_PER_COMPONENT(10),.C_PIXELS_PER_CLK(2)) b(clk,h,v,de,data,h2,v2,e2,q2);
task sample;
    input [2:0] ctrl; input [59:0] value;
    reg [59:0] expected;
    begin
        {h,v,de}=ctrl; data=value; expected=de ? value : 0; #2; clk=1; #1;
        if ({h1,v1,e1}!==ctrl || {h2,v2,e2}!==ctrl ||
            q1!==expected[23:0] || q2!==expected) $display("VIDEO_FAIL sample");
        clk=0; #1;
    end
endtask
initial begin
    clk=0;
    sample(3'b001,60'hface12345abcdef);
    h=1; de=0; data=0; #1;
    if (h1!==0 || e2!==1 || q2!==60'hface12345abcdef) $display("VIDEO_FAIL delay");
    sample(3'b100,60'h123); sample(3'b010,60'h456);
    sample(3'b001,60'h987654321012345);
    $display("VIDEO_PASS"); $finish;
end endmodule""")
            report = verify([rtl,tb], "bench", [], True, 10, "VIDEO_PASS", "VIDEO_FAIL")
            self.assertTrue(report["passed"], report)

    def test_each_catalog_entry_opens_its_own_design_page(self):
        names = profiles([])["available"]
        entries = profiles(names)["profiles"]
        self.assertEqual(len({entry["reference"] for entry in entries}), len(names))
        for entry in entries:
            with self.subTest(protocol=entry["protocol"]):
                leaf = Path(entry["reference"])
                parent = Path(entry["family_reference"])
                self.assertEqual(leaf.parent, parent.with_suffix(""))
                self.assertIn(f"]({leaf.parent.name}/{leaf.name})", parent.read_text(encoding="utf-8"))
                for heading in ("## 模块边界", "## 端口与采样", "## 功能实现", "## 输入组合与预期效果"):
                    self.assertIn(heading, entry["detail"])
                self.assertIn("## 位宽与参数", entry["detail"])
        uart = profiles(["USART-async"])["profiles"][0]
        path = Path(uart["reference"]).parent
        wave = json.loads((path / "uart-8n1.json").read_text(encoding="utf-8"))["signal"][1]["wave"]
        values = []
        for ch in wave:
            values.append(values[-1] if ch == "." else int(ch))
        self.assertEqual(values, [1, 0, *((0x53 >> bit) & 1 for bit in range(8)), 1])
        self.assertTrue((path / "uart-8n1.svg").is_file())

    def test_signal_names_keep_the_owning_protocol(self):
        names = profiles([])["available"]
        for entry in profiles(names)["profiles"]:
            ports = re.findall(r"\b(?:io|i|o)_([a-z][a-z0-9_]*)\b", entry["detail"])
            allowed = (entry["port_prefix"] + "_",)
            if entry["protocol"] == "SGMII":
                allowed += ("gmii_",)  # PCS 客户侧引脚属于 GMII。
            for name in ports:
                with self.subTest(protocol=entry["protocol"], name=name):
                    self.assertTrue(name.startswith(allowed))
        uart = profiles(["UART"])["profiles"][0]
        pins = set(re.findall(r"\b[io]_uart_[a-z_]+\b", uart["detail"].split("```verilog")[1].split("```")[0]))
        table = uart["detail"].split("## 端口与采样")[1].split("## 功能实现")[0]
        self.assertEqual(pins, set(re.findall(r"\b[io]_uart_[a-z_]+\b",table)))
        self.assertIn("i_uart_tx_data", pins)
        self.assertIn("parameter integer C_DATA_BITS = 8", uart["detail"])
        self.assertRegex(uart["detail"], r"\[C_DATA_BITS-1:0\]\s+i_uart_tx_data")
        self.assertRegex(uart["detail"], r"\[C_DATA_BITS-1:0\]\s+o_uart_rx_data")
        wave = Path(uart["reference"]).with_name("uart-8n1.json")
        self.assertIn(json.loads(wave.read_text())["signal"][1]["name"], pins)

    def test_aliases_variants_and_bridges(self):
        result = profiles(["IIC", "i²c", "rs232", "AXI4_Lite", "RGMII-ID", "AHB-Lite", "ACE-Lite"])
        self.assertTrue(result["passed"])
        self.assertEqual([p["protocol"] for p in result["profiles"]],
                         ["I2C", "RS-232", "AXI4-Lite", "RGMII-ID", "AHB-Lite", "ACE-Lite"])
        self.assertEqual(profiles(["vendor-link"])["needs_specification"], ["vendor-link"])

    def test_dispatch_and_written_spec(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            first = dispatch(root, protocols=["AXI4-Lite", "SPI"])
            self.assertEqual(first["next_skill"], "readable-verilog-spec")
            self.assertIn("readable-verilog-bus", [s["skill"] for s in first["active_skills"]])
            spec = {"name":"spi_input", "description":"片选有效时采样 MOSI 的输入级草稿",
                    "ports":[{"name":name,"direction":direction} for name,direction in
                             [("i_spi_sclk","input"),("i_spi_cs_n","input"),("i_spi_mosi","input"),("o_spi_sampled_bit","output")]],
                    "timing_diagrams":[{"id":"sample","wavejson":{"signal":[
                        {"name":"i_spi_sclk","wave":"p."},{"name":"i_spi_cs_n","wave":"0."},
                        {"name":"i_spi_mosi","wave":"01"},{"name":"o_spi_sampled_bit","wave":"01"}]}}]}
            spec["bus_interfaces"] = [{"name":"cfg","protocol":"SPI","role":"target","transfer":"CS 有效时在配置的采样沿接收一位","revision":"器件模式 0"}]
            path = root/"docs/spec/spec.json"
            path.write_text(json.dumps(spec))
            result = dispatch(root)
            self.assertEqual(result["bus_contracts"]["selected"], ["SPI"])
            self.assertEqual(result["bus_contracts"]["port_prefixes"], {"SPI": "spi"})
            self.assertEqual(Path(result["bus_contracts"]["references"]["SPI"]).name, "spi.md")
            write_specs(load_spec(path),root/"preview")
            self.assertIn("器件模式 0",(root/"preview/spi_input/spi_input_spec.md").read_text(encoding="utf8"))

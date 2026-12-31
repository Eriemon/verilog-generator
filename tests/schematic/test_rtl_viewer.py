"""Real elaboration and isolated HTTP tests. Only temporary project copies may be edited."""
from pathlib import Path
from tempfile import TemporaryDirectory
from http.client import HTTPConnection
import json
import threading
import unittest

from verilog_generator.schematic.extract import extract, preview
from verilog_generator.schematic.server import create_server
from verilog_generator.schematic.parameters import save_parameters

CHILD = """
module lane #(parameter W=3)(input [W-1:0] a, output [W-1:0] y);
assign y = ~a;
endmodule
"""
PARENT = """
module bridge #(parameter TOTAL=9)(input clk, input [TOTAL-1:0] a, output reg [TOTAL-1:0] y);
localparam LOW = TOTAL / 2;
wire [LOW-1:0] lo;
wire [TOTAL-LOW-1:0] hi;
lane #(.W(LOW)) left(.a(a[LOW-1:0]),.y(lo));
lane #(TOTAL-LOW) right(a[TOTAL-1:LOW],hi);
always @(posedge clk) y <= {hi,lo};
endmodule
"""


class RTLViewer(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name).resolve()
        self.rtl=self.root/"rtl"
        self.rtl.mkdir()
        (self.rtl/"lane.v").write_text(CHILD)
        (self.rtl/"bridge.v").write_text(PARENT)

    def test_parameters_and_hierarchy(self):
        data=extract(self.root)
        self.assertEqual(data["top"],"bridge")
        for side, width, binding in (("left","4","LOW"),("right","5","TOTAL-LOW")):
            g=data["graphs"]["bridge."+side]
            p,=g["params"]
            self.assertEqual((p["default"],p["value"],p["binding"]),("3",width,binding))
            self.assertEqual(g["ports"][0]["width"],int(width))
            self.assertEqual(g["nodes"][-1]["kind"],"assign")
            self.assertEqual(g["src"]["file"],"rtl/lane.v")
        g=data["graphs"]["bridge"]
        self.assertEqual({e["signal"] for e in g["edges"]},{"clk","a","lo","hi","y"})
        driver=next(n for n in g["nodes"] if n["kind"]=="always")
        self.assertEqual(driver["src"]["line"],8)
        self.assertIn("posedge clk",driver["title"])
        self.assertEqual({p["label"] for p in driver["pins"] if p["dir"]=="In"},{"clk","lo","hi"})

    def test_isolated_preview_without_source_mutation(self):
        original=extract(self.root)
        new=preview(original,self.root,[],[],"bridge.right",{"W":"7"})
        self.assertEqual(new["ports"][0]["width"],7)
        parent=preview(original,self.root,[],[],"bridge",{"TOTAL":"12"})
        self.assertEqual(parent["params"][1]["value"],"6")
        self.assertEqual(original,extract(self.root))
        for field in ({"LOW":3},{"TOTAL":"1; abort"},{"TOTAL":None}):
            with self.assertRaises(ValueError):
                preview(original,self.root,[],[],"bridge",field)
        (self.rtl/"bridge.v").write_text(PARENT+"\n")
        with self.assertRaisesRegex(ValueError,"改变"):
            preview(original,self.root,[],[],"bridge",{"TOTAL":7})

    def test_generate_selects_only_live_scopes(self):
        (self.rtl/"bridge.v").write_text("""
module array_top(input [1:0] a, output [1:0] y);
genvar i;
for(i=0;i<2;i=i+1) begin : g
  if(i==0) begin : direct
    lane #(.W(1)) u(.a(a[i]),.y(y[i]));
  end else begin : invert
    lane #(.W(1)) u(.a(~a[i]),.y(y[i]));
  end
end
endmodule
""")
        data=extract(self.root)
        self.assertEqual(set(data["graphs"]),{"array_top","array_top.g[0].direct.u","array_top.g[1].invert.u"})
        expr=[n for n in data["graphs"]["array_top"]["nodes"] if n["kind"]=="expression"]
        self.assertEqual(len(expr),1)
        self.assertEqual(expr[0]["title"],"~a[i]")

    def test_unresolved_instance_and_disjoint_drivers(self):
        (self.rtl/"bridge.v").write_text("""
module test(input [1:0] a,output [1:0] y);
wire [1:0] w;
assign w[0]=a[0];
assign w[1]=a[1];
assign y[0]=w[0];
assign y[1]=w[1];
external_ip unknown(.v(w));
endmodule
""")
        g=extract(self.root,top="test")["graphs"]["test"]
        self.assertEqual(g["unresolved"],["unknown"])
        self.assertEqual([(e["source"],e["target"]) for e in g["edges"] if e["signal"]=="w"],
                         [("assign:w[0]","assign:y[0]"),("assign:w[1]","assign:y[1]")])

    def test_workflow_top_and_file_boundaries(self):
        folder=self.root/"reports/workflow"
        folder.mkdir(parents=True)
        (folder/"task.json").write_text(json.dumps({"inputs":{"top":"tb_bridge","sources":["rtl/bridge.v","rtl/lane.v"]}}))
        self.assertEqual(extract(self.root)["top"],"bridge")
        with self.assertRaises(ValueError):
            extract(self.root,["../other.v"])
        with self.assertRaises(ValueError):
            extract(self.root,["rtl/lane.v"],["../"])

    def test_declared_bounds_on_logic_and_port_pins(self):
        (self.rtl/"ranges.v").write_text("""
module ranges(input clk, input [2:5] a, output reg [9:6] y);
wire [8:5] mid;
assign mid=a;
always @(posedge clk) y<=mid;
endmodule
""")
        g=extract(self.root,top="ranges")["graphs"]["ranges"]
        pins={n["kind"]+":"+n["name"]:{p["label"]:p["range"] for p in n["pins"]} for n in g["nodes"]}
        self.assertEqual(pins["assign:mid"],{"a":"[2:5]","mid":"[8:5]"})
        self.assertEqual(pins["always:y"]["mid"],"[8:5]")
        self.assertEqual(pins["always:y"]["y"],"[9:6]")
        self.assertEqual(pins["port:a"]["a"],"[2:5]")

    def test_empty_project_and_late_module(self):
        from verilog_generator.schematic.monitor import Monitor
        with TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()
            live=Monitor(root,(),(),"bridge")
            self.assertEqual(live.health,"waiting")
            (root/"bridge.v").write_text(PARENT)
            live.tick(force=True)
            self.assertEqual(live.health,"ready",live.message)
            def ids():
                return [n["id"] for n in live.snapshot["graphs"]["bridge"]["nodes"]
                        if n["kind"] in {"module","missing"}]
            before=ids()
            self.assertEqual(len(before),2)
            (root/"lane.v").write_text(CHILD)
            live.tick(force=True)
            self.assertEqual(before,ids())
            self.assertEqual(len(live.snapshot["graphs"]),3)

    def test_independent_refresh_clocks(self):
        from unittest.mock import patch
        from verilog_generator.schematic.monitor import Monitor
        with patch("verilog_generator.schematic.monitor.monotonic") as clock:
            clock.return_value=1
            live=Monitor(self.root,(),(),None)
            before=live.snapshot
            (self.rtl/"bridge.v").write_text(PARENT.replace("TOTAL=9","TOTAL=11"))
            clock.return_value=5.7
            live.tick()
            self.assertIs(before,live.snapshot)
            clock.return_value=6
            live.tick()
            self.assertNotEqual(before["revision"],live.snapshot["revision"])
            self.assertEqual(live.snapshot["graphs"]["bridge"]["ports"][1]["width"],11)
            after=live.snapshot
            clock.return_value=11
            live.tick()
            self.assertIs(after,live.snapshot)

    def change(self,path,values,snapshot=None):
        return save_parameters(snapshot or extract(self.root),self.root,(),(),None,path,values)

    def test_top_literal_roundtrip_and_conflict(self):
        source=self.rtl/"bridge.v"
        raw=("\ufeff// 位宽说明\n"+PARENT.replace("TOTAL=9","TOTAL=16'h00_09 /* 宽度 */")).replace("\n","\r\n").encode()
        source.write_bytes(raw)
        snapshot=extract(self.root)
        self.assertEqual(self.change("bridge",{"TOTAL":12}),"rtl/bridge.v")
        self.assertEqual(source.read_bytes(),raw.replace(b"00_09",b"00_0c"))
        self.assertEqual(extract(self.root)["graphs"]["bridge.right"]["ports"][0]["width"],6)
        with self.assertRaisesRegex(ValueError,"改变"):
            self.change("bridge",{"TOTAL":10},snapshot)

    def test_instance_only_new_constant_and_append(self):
        source=self.rtl/"bridge.v"
        child=self.rtl/"lane.v"
        child.write_text(CHILD.replace("W=3","W=4, parameter BIAS=0"))
        original=child.read_bytes()
        raw=PARENT.replace("lane #(.W(LOW)) left","lane left").replace("lane #(TOTAL-LOW) right","lane #(5) right")
        source.write_bytes(raw.encode())
        self.change("bridge.left",{"BIAS":"7"})
        first=raw.replace("lane left","lane #(.BIAS(7)) left")
        self.assertEqual(source.read_bytes(),first.encode())
        self.change("bridge.left",{"BIAS":2})
        self.change("bridge.right",{"BIAS":8})
        self.assertEqual(source.read_bytes(),first.replace("BIAS(7)","BIAS(2)").replace("#(5)","#(5,8)").encode())
        self.assertEqual(child.read_bytes(),original)
        graphs=extract(self.root)["graphs"]
        self.assertEqual([graphs["bridge."+k]["params"][1]["value"] for k in ("left","right")],["2","8"])

    def test_multiline_comments_and_styles(self):
        file=self.rtl/"bridge.v"
        (self.rtl/"lane.v").write_text(CHILD.replace("W=3","W=4, parameter BIAS=0"))
        for old,new in [
            ("lane left(\n\t.a", "lane #(\n\t.BIAS(6)\n)left(\n\t.a"),
            ("lane #(\n    .W    ( 4 ) // 说明\n) left (\n    .a",
             "lane #(\n    .W    ( 4 ), // 说明\n    .BIAS ( 6 )\n) left (\n    .a"),
            ("lane #(.BIAS()) left(.a","lane #(.BIAS(6)) left(.a")]:
            text=PARENT.replace("lane #(.W(LOW)) left(.a",old).replace("\n","\r\n")
            file.write_bytes(text.encode())
            self.change("bridge.left",{"BIAS":6})
            self.assertEqual(file.read_bytes(),text.replace(old.replace("\n","\r\n"),new.replace("\n","\r\n")).encode())

    def test_locked_binding_invalid_and_width_conflict(self):
        src=self.rtl/"bridge.v"
        before=src.read_bytes()
        for name,changes in [("bridge",{"LOW":2}),("bridge",{"TOTAL":"1; endmodule"}),
                             ("bridge.right",{"W":3}),("../evil",{"W":3})]:
            with self.assertRaises(ValueError):
                self.change(name,changes)
            self.assertEqual(src.read_bytes(),before)
        src.write_text(PARENT.replace(".W(LOW)",".W(4)"))
        before=src.read_bytes()
        with self.assertRaisesRegex(ValueError,"位宽"):
            self.change("bridge.left",{"W":6})
        self.assertEqual(src.read_bytes(),before)

    def test_shared_site_and_macro_are_locked(self):
        src=self.rtl/"bridge.v"
        for header in ["\x60define WVAL 4\nmodule bridge; lane #(.W(\x60WVAL)) u(); endmodule",
                       "module mid; lane u(); endmodule\nmodule bridge; mid m1(); mid m2(); endmodule",
                       "module bridge; lane u(), v(); endmodule"]:
            src.write_text(header)
            data=extract(self.root)
            target=next(k for k in data["graphs"] if k.endswith(".u"))
            self.assertFalse(data["graphs"][target]["params"][0]["editable"])
            with self.assertRaisesRegex(ValueError,"锁定"):
                self.change(target,{"W":6},data)

    def test_header_change_invalid_value_and_atomic_failure(self):
        from unittest.mock import patch
        src=self.rtl/"bridge.v"
        header=self.rtl/"settings.vh"
        header.write_text("// original\n")
        src.write_text("\x60include \"settings.vh\"\n"+PARENT)
        data=extract(self.root)
        before=src.read_bytes()
        header.write_text("// changed externally\n")
        with self.assertRaisesRegex(ValueError,"改变"):
            self.change("bridge",{"TOTAL":12},data)
        with self.assertRaises(ValueError):
            self.change("bridge",{"TOTAL":0})
        with patch("verilog_generator.schematic.parameters.os.replace",side_effect=PermissionError):
            with self.assertRaises(PermissionError):
                self.change("bridge",{"TOTAL":12})
        self.assertEqual(src.read_bytes(),before)
        self.assertFalse(list(self.rtl.glob("*.tmp")))

    def test_local_api_and_refresh_failure(self):
        server=create_server(self.root)
        worker=threading.Thread(target=server.serve_forever,daemon=True)
        worker.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        def request(endpoint,body=None,headers=None):
            conn=HTTPConnection(*server.server_address,timeout=5)
            try:
                conn.request("GET" if body is None else "POST", endpoint,
                             None if body is None else json.dumps(body),headers or {})
                rep=conn.getresponse()
                return rep.status,rep.read()
            finally:
                conn.close()
        code,result=request("/api/design")
        data=json.loads(result)
        self.assertEqual(code,200)
        self.assertEqual(request("/api/design",headers={"Host":"other.invalid"})[0],403)
        self.assertEqual(request("/../rtl/bridge.v")[0],404)
        saved={"revision":data["revision"],"layout":{"bridge":{"positions":{"module:left":[60,70]},"locks":[],"bends":{}}}}
        self.assertEqual(request("/api/layout",saved)[0],403)
        trusted={"X-Schematic":"1"}
        self.assertEqual(request("/api/layout",dict(saved,layout={"bridge":{"other":"text"}}),trusted)[0],400)
        self.assertEqual(request("/api/layout",saved,trusted)[0],200)
        self.assertEqual(json.loads(request("/api/design")[1])["layout"],saved["layout"])
        old=(self.rtl/"bridge.v").read_bytes()
        (self.rtl/"bridge.v").write_text("module bridge(")
        self.assertEqual(request("/api/refresh",saved,trusted)[0],400)
        self.assertEqual(json.loads(request("/api/design")[1])["revision"],data["revision"])
        (self.rtl/"bridge.v").write_bytes(old+b"\n")
        self.assertEqual(request("/api/refresh",saved,trusted)[0],200)
        self.assertEqual(request("/api/layout",saved,trusted)[0],400)


if __name__=="__main__":
    unittest.main()

"""Integration tests for local schematic edits and the workflow handshake."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from verilog_generator.dispatch import dispatch
from verilog_generator.schematic.edits import edit
from verilog_generator.schematic.extract import extract
from verilog_generator.schematic.revisions import history, verified

DESIGN = """// internal net data is not an edit target
module leaf(input data, output y);
assign y = ~data;
endmodule
module demo(input clk, input a, output reg q);
wire data;  // 内部线
leaf u(.data(a), .y(data));
// 锁存结果
always @(posedge clk) q <= data;
endmodule
"""


class Revisions(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name).resolve()
        (self.root/"rtl").mkdir()
        self.file=self.root/"rtl/design.v"
        self.file.write_bytes(("\ufeff"+DESIGN.replace("\n","\r\n")).encode())

    def request(self,kind="signal",key="data",action="edit",path="demo",**fields):
        return edit(extract(self.root),self.root,(),(),None,
                    dict(kind=kind,object=key,path=path,**fields),action)

    def test_rename_comment_scope_and_conflict(self):
        before=self.file.read_bytes()
        args=dict(name="inverted",comment="反相结果")
        diff=self.request(action="diff",**args)
        self.assertEqual(self.file.read_bytes(),before)
        self.assertEqual(history(self.root),[])
        self.request(**args)
        after=self.file.read_bytes()
        self.assertEqual(after,before.replace("wire data;  // 内部线".encode(),"wire inverted;  // 反相结果".encode())
                         .replace(b".y(data)",b".y(inverted)").replace(b"q <= data",b"q <= inverted"))
        report=dispatch(self.root)
        self.assertEqual(report["status"],"review_user_edits")
        self.assertEqual(report["next_action"]["changes"][0]["diff"],diff["diff"])
        token=report["next_action"]["token"]
        self.file.write_bytes(after+b"\r\n")
        with self.assertRaises(ValueError):
            dispatch(self.root,ack_edits=token)
        pending=dispatch(self.root,check_edits=True)["next_action"]
        self.assertEqual(pending["conflicts"],["rtl/design.v"])
        dispatch(self.root,ack_edits=pending["token"],opinions=[
            {"id":1,"verdict":"approved","reason":"只修改内部名称和注释，引用已同步。"}])
        self.assertEqual(dispatch(self.root,check_edits=True)["status"],"no_pending_edits")
        self.assertEqual(history(self.root)[0]["state"],"reviewed")
        verified(self.root,{"design_verified":True,"verified_sources":{str(self.file):"wrong"}})
        self.assertEqual(history(self.root)[0]["state"],"reviewed")

    def test_logic_and_stale_ack(self):
        self.request("always","always:q",comment="采样内部数据")
        record=dispatch(self.root,check_edits=True)["next_action"]
        self.assertFalse(record["check_spec"])
        self.request("assign","assign:y",path="demo.u",code="assign y = data;")
        with self.assertRaises(ValueError):
            dispatch(self.root,ack_edits=record["token"])
        self.request("always","always:q",code="always @(posedge clk) begin q <= ~data; end")
        for kind in ("design","debug","optimize"):
            result=dispatch(self.root,task_type=kind)
            self.assertEqual(result["status"],"review_user_edits")
            self.assertTrue(result["next_action"]["check_spec"])
            self.assertEqual(len(result["next_action"]["changes"]),3)
        self.assertIn("采样内部数据",self.file.read_text(encoding="utf8"))

    def test_bad_targets_are_not_written(self):
        old=self.file.read_bytes()
        for name in ["a","u","bad name","2net","wire"]:
            with self.subTest(name=name),self.assertRaises(ValueError):
                self.request(name=name)
        with self.assertRaises(ValueError):
            self.request(key="a",name="new_port")
        for code in ["always @(*) q <= ;","always @(*) q <= data; wire extra;",
                     "always @(*) $finish;","assign q = data;"]:
            with self.subTest(code=code),self.assertRaises(ValueError):
                self.request("always","always:q",code=code)
        with self.assertRaises(ValueError):
            self.request(comment="text\nwire injected;")
        self.assertEqual(old,self.file.read_bytes())
        self.assertFalse(history(self.root))

    def test_inactive_branch_and_padding(self):
        self.file.write_text("module demo(input a, output y);\nwire n;        // 原名\n"
                             "assign n=a;\nassign y=n;    // 输出\nendmodule\n",encoding="utf8")
        self.request(key="n",name="value",comment="新注释")
        data=self.file.read_text(encoding="utf8")
        self.assertIn("wire value;    // 新注释",data)
        self.assertIn("assign y=value; // 输出",data)
        self.file.write_text("module demo(input a,output y); wire n; assign n=a; "
                             "generate if (1) assign y=n; else assign y=~n; endgenerate endmodule")
        self.request(key="n",name="new_name")
        self.assertIn("assign y=new_name; else assign y=~new_name",self.file.read_text())

    def test_publish_failure_and_dispatch_lock(self):
        old=self.file.read_bytes()
        lock=self.root/"reports/workflow/.dispatch-lock"
        lock.mkdir(parents=True)
        with self.assertRaises(ValueError):
            self.request(name="inv")
        lock.rmdir()
        from os import replace
        def fail(src,dest):
            if Path(dest)==self.file:
                raise PermissionError("locked")
            replace(src,dest)
        with patch("os.replace",side_effect=fail),self.assertRaises(PermissionError):
            self.request(name="inv")
        self.assertEqual(old,self.file.read_bytes())
        self.assertEqual(history(self.root),[])

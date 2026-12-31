"""Full-source, multi-file reset and review tests in disposable workspaces."""
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import unittest
from unittest.mock import patch

from verilog_generator.dispatch import dispatch
from verilog_generator.schematic.extract import extract
from verilog_generator.schematic.workspace_edit import update
from verilog_generator.schematic.revisions import history, respond


HOST = """module host(input clk, input rst, input a, output reg q);
wire q1,q2;
lane u(.clk(clk),.rst_n(!rst),.a(a),.q(q1));
lane v(.clk(clk),.rst_n(!rst),.a(q1),.q(q2));
always @(negedge clk) begin
    if(rst) q <= 0;
    else q <= q2;
end
endmodule
"""
LANE = """module lane(input clk, input rst_n, input a, output reg q);
always @(posedge clk or negedge rst_n)
    if (!rst_n) q <= 0;
    else q <= a;
endmodule
"""


class SourceAndReset(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name).resolve()
        self.host=self.root/"host.v"
        self.lane=self.root/"lane.v"
        self.host.write_bytes(("\ufeff"+HOST.replace("\n","\r\n")).encode())
        self.lane.write_bytes(LANE.encode())

    def request(self,data,action="workspace-diff",snapshot=None):
        return update(snapshot or extract(self.root),self.root,(),(),None,data,action)

    def apply(self,settings):
        params=dict(kind="reset",settings=settings)
        report=self.request(params)
        return self.request(dict(params,token=report["token"]),"workspace-save")

    def test_coupled_polarity_and_shared_definition(self):
        settings={"lane":"sync-high"}
        preview=self.request(dict(kind="reset",settings=settings))
        self.assertEqual(len(preview["changes"]),2)
        self.assertEqual(self.lane.read_bytes(),LANE.encode())
        self.assertEqual(history(self.root),[])
        with self.assertRaisesRegex(ValueError,"预览"):
            self.request(dict(kind="reset",settings=settings,token="wrong"),"workspace-save")
        self.apply(settings)
        self.assertEqual(self.host.read_text(encoding="utf-8-sig").count(".rst_n(rst)"),2)
        self.assertIn("always @(posedge clk)\n    if (rst_n)",self.lane.read_text())
        self.assertEqual(len(history(self.root)),2)
        self.apply({"host":"async-low","lane":"async-low"})
        self.assertIn("negedge clk or negedge rst",self.host.read_text())
        self.assertIn("if(!rst)",self.host.read_text())
        self.assertNotIn(".rst_n(!rst)",self.host.read_text())
        self.apply({"lane":"async-high"})
        self.assertIn("posedge clk or posedge rst_n",self.lane.read_text())
        self.assertEqual(self.host.read_text().count(".rst_n(!rst)"),2)
        self.apply({"host":"sync-low"})
        self.assertIn("always @(negedge clk)",self.host.read_text())

    def test_ambiguous_reset_is_not_guessed(self):
        self.host.write_text(HOST.replace("!rst","rst && a"))
        rows=self.request({},"reset-options")["modules"]
        self.assertTrue(next(r for r in rows if r["module"]=="lane")["blocked"])
        with self.assertRaises(ValueError):
            self.apply({"lane":"sync-high"})
        self.assertFalse(history(self.root))

    def test_rollback_second_file(self):
        old=(self.host.read_bytes(),self.lane.read_bytes())
        replace=os.replace
        published=[]
        def fail(src,dst):
            if str(dst).endswith(".v"):
                published.append(dst)
                if len(published)==2:
                    raise PermissionError("busy")
            return replace(src,dst)
        with patch("os.replace",side_effect=fail),self.assertRaises(PermissionError):
            self.apply({"lane":"sync-high"})
        self.assertEqual((self.host.read_bytes(),self.lane.read_bytes()),old)
        self.assertFalse(history(self.root))
        self.assertEqual(len(published),3)

    def test_file_validation_conflicts_and_format(self):
        source=dict(kind="source",file="host.v",code=HOST.replace("wire q1","// 信号\nwire q1"))
        old=extract(self.root)
        for extra in [dict(file="../host.v"),dict(code="module broken("),dict(code=HOST+"\n\x60include \"other.v\"")]:
            with self.assertRaises(ValueError):
                self.request({**source,**extra},"workspace-save")
        self.assertFalse(history(self.root))
        self.request(source,"workspace-save")
        self.assertEqual(self.host.read_bytes(),("\ufeff"+source["code"].replace("\n","\r\n")).encode())
        with self.assertRaisesRegex(ValueError,"改变"):
            self.request(source,"workspace-save",old)

    def test_parameter_alignment(self):
        from verilog_generator.schematic.parameters import save_parameters
        self.host.write_text(HOST.replace("module host(", "module host #(parameter COUNT=9      // count\n)("))
        before=self.host.read_text()
        save_parameters(extract(self.root),self.root,[],[],None,"host",{"COUNT":10})
        self.assertEqual(self.host.read_text(),before.replace("COUNT=9      //","COUNT=10     //"))

    def test_feedback_cycle(self):
        self.request(dict(kind="source",file="host.v",code=HOST+"// user\n"),"workspace-save")
        token=dispatch(self.root,check_edits=True)["next_action"]["token"]
        dispatch(self.root,start_review=token)
        self.assertEqual(history(self.root)[0]["state"],"reviewing")
        with self.assertRaises(ValueError):
            dispatch(self.root,ack_edits=token,opinions=[dict(id=1,verdict="approved")])
        dispatch(self.root,ack_edits=token,opinions=[dict(id=1,verdict="question",reason="需要核对意图",question="保留此行？")])
        self.assertEqual(dispatch(self.root)["status"],"await_edit_reply")
        reply=dict(id=1,turn=1,mode="reply",text="保留")
        respond(self.root,reply)
        with self.assertRaises(ValueError):
            respond(self.root,reply)
        review=dispatch(self.root)["next_action"]
        self.assertEqual(review["changes"][0]["conversation"][-1]["text"],"保留")
        dispatch(self.root,ack_edits=review["token"],opinions=[dict(id=1,verdict="suggestion",reason="注释",suggestion="说明目的")])
        respond(self.root,dict(id=1,turn=3,mode="accept"))
        self.assertEqual(dispatch(self.root)["next_action"]["changes"][0]["conversation"][-1]["mode"],"accept")
        self.assertTrue(self.host.read_text(encoding="utf-8-sig").endswith("// user\n"))

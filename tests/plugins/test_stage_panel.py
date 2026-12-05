"""Exercise the native todos projection consumed by the DSH web conversation dock."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

CLI = os.environ.get("DSH_CLI_JS")


@unittest.skipUnless(CLI and shutil.which("node"), "requires an existing DSH installation")
class StagePanel(unittest.TestCase):
    def test_dispatch_supplies_native_web_todo_updates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            profile = root / "home/profiles/probe"
            profile.mkdir(parents=True)
            (profile/"package.json").write_text(json.dumps({"type":"module","dsh":{"profile":{"bundles":["@deepseek-ai/dsh-base"]}}}))
            (profile/"cordis.yml").write_text("[]")
            (profile/"cordis.patch.yml").write_text("- insert:\n    - {id: stage-observer, name: ./observe.mjs}\n")
            spec_work = root/"design"
            spec_work.mkdir()
            def cli(*args):
                proc = subprocess.run([sys.executable, "-B", "-m", "verilog_generator", "dispatch", "--brief",
                                       "--dsh-session", "panel-test", "--work-dir", str(spec_work), *args],
                                      capture_output=True, timeout=30)
                self.assertIn(proc.returncode, (0,1), proc.stderr)
                return json.loads(proc.stdout)
            first = cli("--task-type", "design", "--goal", "测试 RTL 进度")
            self.assertEqual(first["stage_progress"]["current_order"], 2)
            second = cli("--task-type", "optimize", "--goal", "优化现有设计")
            source = spec_work/"unit.v"
            source.write_text("module unit; endmodule")
            third = cli("--source", str(source))
            (profile/"receipts.json").write_text(json.dumps([first, second, third]), encoding="utf8")
            (profile/"observe.mjs").write_text("""
import {readFileSync} from 'node:fs'
export const inject=['agents','sessionProjections','tools']
export function apply(ctx) {
  const watchdog=setTimeout(()=>{console.error('panel probe timed out');process.exit(2)},15000)
  setImmediate(async()=>{
    try {
      const handle=await ctx.agents.create({sessionId:'panel-test',meta:{cwd:process.cwd()}})
      const session=handle.agent.session
      const receipts=JSON.parse(readFileSync(new URL('./receipts.json',import.meta.url),'utf8'))
      const snapshots=[]
      for (const report of receipts) {
        const update=report.next_action.stage_update
        const tool=ctx.tools.get(update.tool,handle.agent)
        if (!tool) throw Error('Native DSH todo tool unavailable')
        await tool.execute(update.arguments,{agent:handle.agent,signal:new AbortController().signal})
        snapshots.push(ctx.sessionProjections.snapshot(session,['todos']).values.todos)
      }
      console.log('RVG_PANEL '+JSON.stringify({snapshots,writes:session.snapshotEvents().filter(e=>e.type==='todo/write').length}))
      await handle.dispose(); clearTimeout(watchdog);process.exit(0)
    } catch(e){console.error(e);process.exit(1)}
  })
}
""",encoding="utf8")
            env=dict(os.environ,DSH_HOME=str(root/"home"),DSH_AGENTS_HOME=str(root/"agents"),CI="true",npm_config_offline="true")
            proc=subprocess.run(["node",CLI,"--profile","probe"],cwd=profile,env=env,stdin=subprocess.DEVNULL,
                                capture_output=True,encoding="utf8",errors="replace",timeout=50)
            self.assertEqual(proc.returncode,0,(proc.stdout+proc.stderr)[-4000:])
            row=next(s.split("RVG_PANEL ",1)[1] for s in proc.stdout.splitlines() if "RVG_PANEL " in s)
            got=json.loads(row)
            for report,items in zip((first,second,third),got["snapshots"]):
                self.assertEqual(items,report["next_action"]["stage_update"]["arguments"]["todos"])
                self.assertEqual(sum(i["status"]=="in_progress" for i in items),1)
            self.assertEqual(got["writes"],3)

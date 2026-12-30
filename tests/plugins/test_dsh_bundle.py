"""Verify the distributable bundle and its registration in an isolated DSH profile."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest

from tools.install_suite import MEMBERS, checks

ROOT = Path(__file__).resolve().parents[2]
CLI = os.environ.get("DSH_CLI_JS")


@unittest.skipUnless(shutil.which("npm"), "npm is required to build a DSH bundle")
class HarnessBundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.root = Path(cls.temp.name)
        subprocess.run([sys.executable, "-B", ROOT / "tools/package_dsh_plugin.py", "--out-dir", cls.root],
                       cwd=ROOT, check=True, capture_output=True)
        cls.archive, = cls.root.glob("*.tgz")

    def test_pack_uses_canonical_skills(self):
        with tarfile.open(self.archive) as bundle:
            names = set(bundle.getnames())
            self.assertFalse(any(".venv" in Path(name).parts for name in names))
            manifest = json.load(bundle.extractfile("package/package.json"))
            self.assertEqual(manifest["version"], (ROOT / "VERSION").read_text().strip().removeprefix("v"))
            self.assertIn("package/cordis.patch.yml", names)
            self.assertEqual({n.split("/")[2] for n in names if n.startswith("package/skills/")}, set(MEMBERS))
            for member in MEMBERS:
                rel = Path("skills", member, "SKILL.md")
                entry = checks["skill_directory"](ROOT / "skills", member) / "SKILL.md"
                self.assertEqual(bundle.extractfile("package/" + rel.as_posix()).read(), entry.read_bytes())
            self.assertIn("package/skills/readable-verilog-generator/scripts/check_environment.py", names)
            self.assertTrue(any(n.startswith("package/assets/offline/") and n.endswith(".whl") for n in names))

    def test_pack_uses_plugin_readme_with_versioned_links(self):
        source = (ROOT / "plugins/deepseek-harness/README.md").read_text(encoding="utf8")
        with tarfile.open(self.archive) as bundle:
            manifest = json.load(bundle.extractfile("package/package.json"))
            version = manifest["version"]
            readme = bundle.extractfile("package/README.md").read().decode("utf8")
        repo = f"https://github.com/Eriemon/verilog-generator/blob/v{version}/"
        raw = f"https://raw.githubusercontent.com/Eriemon/verilog-generator/v{version}/"
        self.assertEqual(readme.replace(repo, "").replace(raw, ""), source)
        self.assertIn("precision analysis", manifest["description"])
        self.assertIn("dsh plugin --profile web add " + manifest["name"], readme)
        self.assertIn("readable-verilog-precision", readme)
        self.assertIn("## v" + version, readme)
        self.assertIn("https://github.com/Eriemon/verilog-generator#视频演示", readme)
        self.assertIn(f"]({raw}assets/readme/i2s-harness-session.gif)", readme)
        self.assertIn(f"]({repo}skills/readable-verilog-generator/SKILL.md)", readme)
        self.assertEqual(re.findall(r"(?ms)^```.*?^```$", readme), re.findall(r"(?ms)^```.*?^```$", source))

    @unittest.skipUnless(CLI, "set DSH_CLI_JS to the target dsh/lib/bin.js for live registration")
    def test_profile_loads_skills_and_runtime_tool(self):
        env = dict(os.environ, DSH_HOME=str(self.root / "home"), DSH_AGENTS_HOME=str(self.root / "agents"),
                   CI="true", npm_config_offline="true", READABLE_VERILOG_ENV=str(self.root / "missing"),
                   RVG_TEST_WARM_ENV=sys.prefix)

        def host(*args):
            result = subprocess.run(["node", CLI, *args], cwd=self.root, env=env, stdin=subprocess.DEVNULL,
                                    capture_output=True, encoding="utf-8", errors="replace", timeout=60)
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            return result.stdout

        host("plugin", "--profile", "verilog-test", "add", self.archive)
        profile = self.root / "home/profiles/verilog-test"
        settings = json.loads((profile / "package.json").read_bytes())
        self.assertIn("dsh-readable-verilog", settings["dsh"]["profile"]["bundles"])
        self.assertIn("id: readable-verilog-suite", host("--profile", "verilog-test", "--dump-config"))
        from verilog_generator.dispatch import dispatch
        work = self.root / "uart"
        work.mkdir()
        spec = work / "spec.json"
        template = json.loads((ROOT / "skills/readable-verilog-spec/references/capture-spec.json").read_bytes())
        doc = {k: template.pop(k) for k in ("schema", "implementation_target", "model_cases")}
        second = json.loads(json.dumps(template))
        second["name"] = "capture_aux"
        for diagram in second["timing_diagrams"]:
            diagram.pop("model_case", None)
        doc.update(model_top=template["name"], modules=[template, second])
        spec.write_text(json.dumps(doc))
        env["RVG_TEST_WORK"] = str(work)
        questions_work = self.root / "scope-work"
        questions = [["每声道的采样位宽？", "16 位有符号", "24 位有符号"], ["下游停顿时保留几帧？", "一帧", "两帧"]]
        scope_start = dispatch(questions_work, goal="设计 I2S 接收器", spec_questions=questions, dsh_session="scope-probe")
        env["RVG_SCOPE_WORK"] = str(questions_work)
        pending = dispatch(work, dsh_session="verilog-probe")
        from verilog_generator.__main__ import compact_report
        brief = compact_report(pending, work / ".readable-verilog/last-run.json", brief=True)
        self.assertEqual(brief["next_action"]["spec_files"], pending["spec_files"])
        self.assertEqual(brief["next_action"]["tool"], "verilog_confirm_spec")
        self.assertTrue(brief["next_action"]["wait_for_user_reply"])
        self.assertNotIn("spec_files", brief)
        self.assertNotIn("required_entries", brief["next_action"])
        revision = pending["revision"]
        with self.assertRaisesRegex(ValueError, "缺少本次用户确认"):
            dispatch(work, confirm=revision)
        observer = profile / "observe.mjs"
        observer.write_text("""
export const inject = ['skills', 'tools', 'agents']
export function apply(ctx) {
  let approve = false
  let review
  let scopePrompts = 0
  ctx.on('user-questions/request', async request => {
    if (request.questions[0].id.startsWith('spec_')) {
      scopePrompts++
      if (scopePrompts === 1) {
        const [first, second, style] = request.questions
        if (first.options[0].label !== '16 位有符号' || second.options[1].label !== '两帧') throw Error('Missing choices')
        return {answers: [{id:first.id, selected:[first.options[0].label]}, {id:second.id, selected:[], custom:'可以'}, {id:style.id, selected:[style.options[1].label]}]}
      }
      if (request.questions.length !== 1 || request.questions[0].id !== 'spec_2') throw Error('Repeated answered choice')
      return {answers:[{id:'spec_2', selected:[], custom:'使用深度为 4 的 FIFO'}]}
    }
    review = request.questions[0]
    return {answers: [{id: review.id, selected: [approve ? '确认当前版本' : '需要修改']}]}
  })
  const watchdog = setTimeout(() => { console.error('DSH probe did not finish'); process.exit(2) }, 15000)
  setImmediate(async () => {
    try {
      for (let i = 0; i < 60 && !ctx.tools.get('verilog_runtime'); i++) {
        await new Promise(resolve => setTimeout(resolve, 50))
      }
      const handle = await ctx.agents.create({sessionId:'verilog-probe', meta:{cwd:process.env.RVG_TEST_WORK}})
      const scope = handle.agent
      const skills = await ctx.skills.list({scope, cwd:process.cwd()})
      const tool = ctx.tools.get('verilog_runtime', scope)
      const runtime = JSON.parse(await tool.execute({}, {agent:scope, signal:new AbortController().signal}))
      process.env.READABLE_VERILOG_ENV = process.env.RVG_TEST_WARM_ENV
      const warm = JSON.parse(await tool.execute({}, {agent:scope, signal:new AbortController().signal}))
      const main = await ctx.skills.get('readable-verilog-generator', {scope, cwd:process.cwd()})
      const names = skills.filter(x => x.provider === 'readable-verilog-suite').map(x => x.name)
      const confirm = ctx.tools.get('verilog_confirm_spec', scope)
      const answer = id => confirm.execute({}, {agent:scope, callId:id, signal:new AbortController().signal})
      const rejected = JSON.parse(await answer('declined-test'))
      approve = true
      const accepted = JSON.parse(await answer('approved-test'))
      const scopeHandle = await ctx.agents.create({sessionId:'scope-probe', meta:{cwd:process.env.RVG_SCOPE_WORK}})
      const partial = JSON.parse(await ctx.tools.get('verilog_confirm_spec', scopeHandle.agent).execute({}, {
        agent:scopeHandle.agent, callId:'partial-test', signal:new AbortController().signal
      }))
      const answered = JSON.parse(await ctx.tools.get('verilog_confirm_spec', scopeHandle.agent).execute({}, {
        agent:scopeHandle.agent, callId:'answered-test', signal:new AbortController().signal
      }))
      const replayed = JSON.parse(await ctx.tools.get('verilog_confirm_spec', scopeHandle.agent).execute({}, {
        agent:scopeHandle.agent, callId:'replayed-test', signal:new AbortController().signal
      }))
      await scopeHandle.dispose()
      console.log('RVG_PROFILE ' + JSON.stringify({runtime,warm,names,main:main.path,rejected,accepted,review,partial,answered,replayed,scopePrompts}))
      await handle.dispose()
      clearTimeout(watchdog)
      process.exit(0)
    } catch (error) { console.error(error); process.exit(1) }
  })
}
""", encoding="utf-8")
        patch = profile / "observe.yml"
        patch.write_text("- insert:\n    - id: observe-verilog\n      name: ./observe.mjs\n", encoding="utf-8")
        log = host("--profile", "verilog-test", "--patch", patch)
        row, = [line.partition("RVG_PROFILE ")[2] for line in log.splitlines() if "RVG_PROFILE " in line]
        result = json.loads(row)
        self.assertEqual(set(result["names"]), set(MEMBERS))
        runtime = result["runtime"]
        self.assertEqual(runtime["provider"], "readable-verilog-suite")
        self.assertEqual(Path(runtime["skill_directory"]).resolve(), Path(result["main"]).resolve().parent)
        self.assertTrue(Path(runtime["runtime_lookup"][2]).is_file())
        self.assertEqual(runtime["interpreter_status"], "missing")
        self.assertIsNone(runtime["first_dispatch"])
        self.assertEqual(runtime["setup"], runtime["runtime_lookup"][:-1])
        self.assertRegex(runtime["routing_sha256"], r"^[0-9a-f]{64}$")
        self.assertRegex(runtime["bundle_source_sha256"], r"^[0-9a-f]{64}$")
        self.assertEqual(runtime["version"], (ROOT / "VERSION").read_text().strip().removeprefix("v"))
        self.assertIn("verilog-probe", runtime["dispatch_args"])
        self.assertFalse(result["rejected"]["approved"])
        self.assertTrue(result["answered"]["answered"])
        self.assertFalse(result["partial"]["answered"])
        self.assertEqual(result["partial"]["next_action"]["kind"], "ask_user")
        self.assertEqual(result["scopePrompts"], 2)
        self.assertEqual(result["answered"]["answers"][0]["selected"], ["16 位有符号"])
        self.assertEqual(result["answered"]["answers"][1]["custom"], "使用深度为 4 的 FIFO")
        self.assertEqual(result["answered"], result["replayed"])
        self.assertEqual([a["id"] for a in result["answered"]["answers"]], ["spec_1", "spec_2", "spec_3"])
        continuation = result["answered"]["next_action"]
        self.assertEqual(continuation["kind"], "prepare_spec")
        self.assertIn("--spec-answered", continuation["resume_after_work"])
        self.assertIn("--brief", continuation["resume_after_work"])
        from verilog_generator.specs.specification import create_draft
        create_draft(["receiver"], Path(scope_start["path"]))
        self.assertEqual(dispatch(questions_work, spec_answered=True)["next_action"]["kind"], "edit_spec")
        self.assertEqual(result["review"]["intent"]["kind"], "plan-review")
        self.assertEqual(len(pending["next_action"]["spec_files"]), 2)
        self.assertEqual(brief["next_action"]["question"].count("| 事项 | 本次约定或待选方案 | 验收示例 |"), 2)
        self.assertIn(brief["next_action"]["question"], result["review"]["detail"])
        for path in map(Path, pending["next_action"]["spec_files"]):
            link = path.relative_to(work).as_posix()
            self.assertIn(f"]({link})", result["review"]["detail"])
            detail = result["review"]["detail"].replace(link.rsplit("/", 1)[0] + "/", "")
            self.assertIn(path.read_text(encoding="utf8").replace("\r\n", "\n"), detail.replace("\r\n", "\n"))
        self.assertEqual(result["accepted"]["dispatch_args"][-2:], ["--confirm", revision])
        self.assertEqual(dispatch(work, confirm=revision)["status"], "write_model")
        doc = json.loads(spec.read_bytes())
        doc["modules"][0]["description"] += " Updated behavior."
        spec.write_text(json.dumps(doc))
        new = dispatch(work)
        self.assertNotEqual(new["revision"], revision)
        with self.assertRaisesRegex(ValueError, "缺少本次用户确认"):
            dispatch(work, confirm=new["revision"])
        self.assertEqual(result["warm"]["interpreter_status"], "present")
        self.assertEqual(result["warm"]["first_dispatch"][4:6], ["dispatch", "--brief"])

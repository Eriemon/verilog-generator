"""Verify the distributable bundle and its registration in an isolated DSH profile."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest

from tools.install_suite import MEMBERS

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
                self.assertEqual(bundle.extractfile("package/" + rel.as_posix()).read(), (ROOT / rel).read_bytes())
            self.assertIn("package/skills/readable-verilog-generator/scripts/check_environment.py", names)
            self.assertTrue(any(n.startswith("package/assets/offline/") and n.endswith(".whl") for n in names))

    @unittest.skipUnless(CLI, "set DSH_CLI_JS to the target dsh/lib/bin.js for live registration")
    def test_profile_loads_skills_and_runtime_tool(self):
        env = dict(os.environ, DSH_HOME=str(self.root / "home"), DSH_AGENTS_HOME=str(self.root / "agents"),
                   CI="true", npm_config_offline="true")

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
        observer = profile / "observe.mjs"
        observer.write_text("""
export const inject = ['skills', 'tools', 'agents']
export function apply(ctx) {
  const watchdog = setTimeout(() => { console.error('DSH probe did not finish'); process.exit(2) }, 15000)
  setImmediate(async () => {
    try {
      for (let i = 0; i < 60 && !ctx.tools.get('verilog_runtime'); i++) {
        await new Promise(resolve => setTimeout(resolve, 50))
      }
      const handle = await ctx.agents.create({sessionId:'verilog-probe', meta:{cwd:process.cwd()}})
      const scope = handle.agent
      const skills = await ctx.skills.list({scope, cwd:process.cwd()})
      const tool = ctx.tools.get('verilog_runtime', scope)
      const runtime = JSON.parse(await tool.execute({}, {agent:scope, signal:new AbortController().signal}))
      const main = await ctx.skills.get('readable-verilog-generator', {scope, cwd:process.cwd()})
      const names = skills.filter(x => x.provider === 'readable-verilog-suite').map(x => x.name)
      console.log('RVG_PROFILE ' + JSON.stringify({runtime,names,main:main.path}))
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
        self.assertEqual(runtime["first_dispatch"][4], "dispatch")

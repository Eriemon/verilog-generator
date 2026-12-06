"""Check all maintained PDS Verilog examples with the suite's HDL tools."""
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / "skills/readable-verilog-generator/scripts"
PDS = ROOT / "skills/readable-verilog-pds"


class PdsHdlExamples(unittest.TestCase):
    def test_packaged_examples_follow_format_and_documentation_rules(self):
        # Functional elaboration with generated IP is covered by the installed skill.
        sys.path.insert(0, str(CLI))
        try:
            from verilog_generator.checks.design import review
            from verilog_generator.checks.structure import has_process_comment, nodes
            from verilog_generator.rtl.parse import parse_files
        finally:
            sys.path.pop(0)
        env = {**os.environ, "PYTHONPATH": str(CLI), "PYTHONUTF8": "1"}
        files = sorted(path for path in PDS.rglob("*") if path.suffix in (".v", ".sv"))
        self.assertTrue(files)
        for path in files:
            with self.subTest(path=path.relative_to(PDS)):
                command = [sys.executable, "-m", "verilog_generator", "format", str(path)]
                preview = subprocess.run(command, env=env, capture_output=True)
                self.assertEqual(preview.returncode, 0, preview.stderr)
                self.assertFalse(preview.stdout.strip(), preview.stdout.decode("utf8", errors="replace"))
                regions = subprocess.run(command + ["--check-regions"], env=env, capture_output=True)
                self.assertEqual(regions.returncode, 0, regions.stdout)
                outcome = review([str(path)], [], comment_files=[str(path)], testbench_comments_only=True)
                self.assertTrue(outcome["comments_passed"], outcome["findings"])
                manager, tree = parse_files([path], [])
                previous_end = None
                for assign in nodes(tree.root, {"ContinuousAssign"}):
                    first = assign.getFirstToken()
                    start = manager.getLineNumber(first.location)
                    if previous_end is None or start != previous_end + 1:
                        self.assertTrue(has_process_comment(first, line_only=True),
                                        f"{path.name}:{start}: missing purpose immediately above assign group")
                    previous_end = manager.getLineNumber(assign.getLastToken().location)

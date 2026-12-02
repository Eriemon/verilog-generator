"""Verify edits across inactive branches and synthesis directives using new source fixtures."""
import tempfile
import unittest
from pathlib import Path

from verilog_generator.edits.comments import compare


class CommentCheck(unittest.TestCase):
    def test_plain_comments_and_protected_source(self):
        with tempfile.TemporaryDirectory() as temp:
            before = Path(temp, "before.v")
            after = Path(temp, "after.v")
            text = ('`ifdef LEGACY\nmodule tap; wire a; endmodule\n`else\n'
                    'module tap; initial $display("// a"); endmodule\n`endif\n')
            before.write_text(text)
            for original, changed, expected in (
                ("wire a;", "wire a; // sampled input\n", True),
                ("wire a;", "wire b; // changed input\n", False),
                ("// a", "// b", False),
                ("wire a;", "// synthesis translate_off\nwire a;", False),
                ("`ifdef LEGACY", "`ifndef LEGACY", False),
                ("wire a;", "wire a;", False),
            ):
                with self.subTest(changed=changed):
                    after.write_text(text.replace(original, changed))
                    self.assertEqual(compare(before, after)["passed"], expected)

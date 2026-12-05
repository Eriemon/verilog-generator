"""Check published RTL examples, including declarations in resource guides."""
import re
import unittest
from pathlib import Path

from pyslang import syntax
from verilog_generator.checks.comments import body_comments, header_findings
from verilog_generator.checks.structure import has_purpose, nodes, process_comments, signal_comments
from verilog_generator.formatting.regions import BANNER, display_width
from verilog_generator.rtl.parse import parse_text, source_tokens


ROOT = Path(__file__).resolve().parents[2]
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


def examples(markdown):
    lines = markdown.splitlines()
    fence = None
    for index, line in enumerate(lines):
        if fence is None:
            match = FENCE.match(line)
            if match:
                fence, lang, start = match[1], match[2].strip().lower(), index + 1
        elif re.fullmatch(r" {0,3}" + fence[0] + "{" + str(len(fence)) + r",}\s*", line):
            code = "\n".join(lines[start:index])
            if lang in {"verilog", "systemverilog", "sv", "hdl", "v"} or (
                    lang in {"", "text", "plaintext"} and
                    re.search(r"(?m)^\s*(module\s+\w+\s*[#(;]|always\s*@|assign\s+\w+\s*=)", code)):
                yield start + 1, code
            fence = None


def issues(code):
    """Add parsing context for fragments, but validate only the lines actually shown."""
    has_module = re.search(r"(?m)^\s*module\s+\w+", code)
    complete = has_module and re.search(r"(?m)^\s*endmodule\b", code)
    prefix = "" if has_module else "module documentation_fragment;\n"
    suffix = "" if complete else "\nendmodule"
    if not has_module and re.match(r"\s*(?:if|case|for|repeat|while)\b", re.sub(r"//[^\n]*", "", code)):
        prefix += "initial begin\n"
        suffix = "\nend" + suffix
    tree = parse_text(prefix + code + suffix + "\n")
    manager = tree.sourceManager
    lines = code.splitlines()
    offset = prefix.count("\n")
    found = []

    def report(location, rule, message):
        number = manager.getLineNumber(location) - offset
        if 1 <= number <= len(lines):
            found.append((number, rule, message))

    for module in nodes(tree.root, {"ModuleDeclaration"}):
        if complete:
            for _, rule, text, loc in header_findings(module):
                report(loc, rule, text)
        if has_module:
            for _, rule, text, loc in signal_comments(module, manager, {}, {}):
                report(loc, rule, text)
            for port in getattr(module.header.ports, "ports", ()):
                if not hasattr(port, "declarator"):
                    continue
                direction = getattr(getattr(port.header, "direction", None), "valueText", "")
                name = port.declarator.name
                expected = {"input": "i_", "output": "o_", "inout": "io_"}.get(direction)
                if not expected or not name.valueText.startswith(expected):
                    report(name.location, "port.name", "Specify the direction and its matching name prefix")
        for _, rule, text, loc in body_comments(module):
            # A fragment can start inside a region already introduced by the caller.
            if rule != "region.missing" or complete or any(BANNER.fullmatch(l.strip()) for l in lines[:manager.getLineNumber(loc)-offset-1]):
                report(loc, rule, text)
        for _, rule, text, loc in process_comments(module, testbench=True):
            report(loc, rule, text)
        for decl in nodes(module, {"ParameterDeclaration", "LocalParameterDeclaration"}):
            public = decl.parent.kind.name == "ParameterPortList" and decl.keyword.valueText != "localparam"
            for item in decl.declarators:
                if isinstance(item, syntax.SyntaxNode):
                    n = item.name
                    pattern = r"C_[A-Z0-9][A-Z0-9_]*" if public else r"(?!C_)[A-Z][A-Z_0-9]*"
                    if not re.fullmatch(pattern, n.valueText):
                        report(n.location, "parameter.name", n.valueText)
        for decl in nodes(module, {"DataDeclaration", "NetDeclaration"}):
            if sum(isinstance(d, syntax.SyntaxNode) for d in decl.declarators) > 1:
                report(decl.getFirstToken().location, "declaration.multiple", "Declare each signal separately")

    # Check columns in local function/task examples too, where there is no module port table.
    anchors = {}
    for number, line in enumerate(lines, 1):
        stripped = line.lstrip()
        if not stripped:
            continue
        depth = display_width(line[:len(line) - len(stripped)])
        anchors = {d: col for d, col in anchors.items() if d <= depth}
        if BANNER.fullmatch(stripped) and stripped.endswith("//"):
            anchors[depth] = display_width(line[:-2])
        elif re.match(r"(input|output|inout|parameter|localparam|reg|wire|integer|real|genvar)\b", stripped):
            left, sep, note = line.partition("//")
            if not has_purpose(note):
                found.append((number, "declaration.missing_tail", "Add a purpose comment to this declaration"))
            if sep and (not anchors or display_width(left) != max(anchors[max(anchors)], display_width(left.rstrip()) + 1)):
                found.append((number, "declaration.alignment", "Align the tail with the region's closing //"))
    return found


class MarkdownExamples(unittest.TestCase):
    def test_published_examples(self):
        pages = list(ROOT.glob("*.md"))
        for directory in ("skills", "docs", "assets", "plugins", "tools", "tests"):
            pages.extend((ROOT / directory).rglob("*.md"))
        for page in pages:
            for first, code in examples(page.read_text(encoding="utf-8-sig")):
                with self.subTest(page=str(page.relative_to(ROOT)), line=first):
                    problems = [f"{page}:{first+n-1}: {rule}: {msg}" for n, rule, msg in issues(code)]
                    self.assertFalse(problems, "\n".join(problems))

    def test_missing_comments_in_reference_and_misnamed_port_are_detected(self):
        page = ROOT / "skills/readable-verilog-fpga/references/xilinx/artix-7/analog/XADC.md"
        (_, example), = examples(page.read_text(encoding="utf8"))
        for pattern, change, rule in (
            (r"(?m)^(\s*input wire i_dclk,)[^\n]*", r"\1", "port.missing_comment"),
            (r"(?m)^(\s*wire \[15:0\] status_word;)[^\n]*", r"\1", "declaration.missing_tail"),
            (r"(?m)^\s*//[^\n]*\n(?=\s*wire \[15:0\] status_word;)", "\n", "declaration.missing_comment"),
            (r"(?m)^(\s*input wire i_dclk,)\s+//", r"\1 //", "port.comment_alignment"),
            (r"(?m)^\s*//-+时钟与复位-+//\s*\n", "\n", "port.missing_region"),
            (r"(?m)^// Module Name:.*\n", "", "header.incomplete"),
            (r"(?m)^\s*//[^\n]*\n(?=\s*assign o_temp_code)", "\n", "assign.missing_comment"),
            (r"\bi_dclk\b", "dclk", "port.name"),
        ):
            damaged, count = re.subn(pattern, change, example)
            self.assertGreater(count, 0)
            self.assertIn(rule, {r for _, r, _ in issues(damaged)})
        page = ROOT / "skills/readable-verilog-bus/references/profiles/sampling/adc.md"
        (_, example), = examples(page.read_text(encoding="utf8"))
        damaged, count = re.subn(r"(?m)^\s*//[^\n]*\n(?=\s*always@)", "\n", example)
        self.assertGreater(count, 0)
        self.assertIn("always.missing_comment", {r for _, r, _ in issues(damaged)})

    def test_readme_excerpts_match_the_linked_rtl(self):
        source = (ROOT / "assets/examples/readme/axis_packet_meter.v").read_text(encoding="utf8")
        actual = [t.rawText for t in source_tokens(parse_text(source))]
        for filename in ("README.md", "README-EN.md"):
            (_, example), = examples((ROOT / filename).read_text(encoding="utf8"))
            wrapped = parse_text("module excerpt;\n" + example + "\nendmodule")
            excerpt = [t.rawText for t in source_tokens(wrapped)][3:-1]
            self.assertTrue(any(actual[i:i+len(excerpt)] == excerpt for i in range(len(actual))), filename)

"""基于 pyslang 的语法节点与源码位置生成确定性排版。"""
from __future__ import annotations

from pathlib import Path
import os
import re
import stat
import tempfile

from pyslang import parsing, syntax

from verilog_generator.rtl.parse import parse_text, source_tokens
from verilog_generator.formatting.regions import BANNER as REGION_BANNER, REGIONS, display_width as _display_width, plan


CLOSE = {"end", "endcase", "endgenerate", "endfunction", "endtask", "endmodule"}
OPEN = {"begin", "generate"}
MODULE_HEADER = re.compile(r"(?m)^[ \t]*//[ \t]*(?:Module Name|模块名称)[ \t]*[:：]")

def region_text(text, path=None, labels=None):
    if re.search(r"`(?!timescale\b|default_nettype\b)", text):
        return text, [{"line": 1, "rule": "region.skipped", "message": "含预处理上下文，单独的区域修正保留原文件"}]
    tree = parse_text(text, path)
    data = text.encode("utf-8")
    edits, findings = plan(tree, data, _modules(tree), labels)
    for start, end, replacement in sorted(edits, reverse=True):
        data = data[:start] + replacement + data[end:]
    result = data.decode("utf-8")
    if edits and not tree.root.isEquivalentTo(parse_text(result, path).root):
        raise ValueError("区域修正改变了语法结构")
    return result, findings

HEADER_FIELDS = (
    ("English", ("Company", "Engineer", "Create Date", "Design Name", "Module Name",
                 "Description", "Simulations", "Referrences", "Dependencies", "Version", "Revision Date", "History"),
     "Time             Version     Revised by        Contents"),
    ("Chinese", ("版权归属", "开发人员", "创建日期", "设计名称", "模块名称", "模块说明",
                 "仿真工程", "参考资料", "依赖文件", "当前版本", "修订日期", "修订历史"),
     "时间             版本        修订人            修订内容"),
)


def _header(name):
    lines = []
    for language, fields, history_columns in HEADER_FIELDS:
        lines.append(language.center(82, "/"))
        for label in fields:
            value = name if label in {"Module Name", "模块名称"} else ""
            lines.append(f"// {label}: {value}".rstrip())
        lines.append("// " + history_columns)
    return lines


def _modules(tree):
    root = tree.root
    if root.kind.name == "ModuleDeclaration":
        return [root]
    return [n for n in getattr(root, "members", ()) if n.kind.name == "ModuleDeclaration"]


def _split_plain_declarations(text, tree):
    data = text.encode("utf-8")
    edits = []
    def collect(node):
        if not isinstance(node, syntax.SyntaxNode) or node.kind.name not in {"DataDeclaration", "NetDeclaration"}:
            return
        if node.parent.kind.name not in {"ModuleDeclaration", "GenerateRegion", "GenerateBlock",
                                         "FunctionDeclaration", "TaskDeclaration", "SequentialBlockStatement"}:
            return
        names = [n for n in node.declarators if isinstance(n, syntax.SyntaxNode)]
        if len(names) < 2 or node.attributes:
            return
        start, stop = node.sourceRange.start.offset, node.sourceRange.end.offset
        original = data[start:stop]
        if b"//" in original or b"/*" in original or b"`" in original:
            return
        prefix = data[start:names[0].sourceRange.start.offset]
        parts = [prefix + data[n.sourceRange.start.offset:n.sourceRange.end.offset] + b";" for n in names]
        edits.append((start, stop, b"\n".join(parts)))
    tree.root.visit(collect)
    for start, stop, replacement in reversed(edits):
        data = data[:start] + replacement + data[stop:]
    return data.decode("utf-8")


def _named_mapping_lists(tree):
    groups = []
    def collect(node):
        if not isinstance(node, syntax.SyntaxNode) or node.kind.name != "HierarchyInstantiation":
            return
        instances = [i for i in node.instances if isinstance(i, syntax.SyntaxNode)]
        lists = [(i, i.connections) for i in instances]
        if node.parameters:
            lists.append((node.parameters, node.parameters.parameters))
        for owner, items in lists:
            entries = [i for i in items if isinstance(i, syntax.SyntaxNode)]
            if entries and all(i.kind.name in {"NamedParamAssignment", "NamedPortConnection"} for i in entries):
                commas = [i.location.offset for i in items if isinstance(i, parsing.Token)]
                groups.append((owner, entries, commas))
    tree.root.visit(collect)
    return groups


def _align_mapping_columns(text, tree):
    data = text.encode("utf-8")
    padding = []
    for _, entries, _ in _named_mapping_lists(tree):
        rows = []
        for entry in entries:
            start = entry.dot.location.offset
            left, right = entry.openParen.location.offset, entry.closeParen.location.offset
            if b"\n" in data[start:right]:
                continue
            rows.append((left, right, _display_width(data[start:left].decode()),
                         _display_width(data[left + 1:right].decode())))
        if rows:
            name_width = max(r[2] for r in rows) + 1
            value_width = max(r[3] for r in rows) + 1
            for left, right, name, value in rows:
                padding.extend(((left, name_width - name), (right, value_width - value)))
    parts = []
    start = 0
    for offset, width in sorted(padding):
        parts.extend((data[start:offset], b" " * width))
        start = offset
    return (b"".join(parts) + data[start:]).decode("utf-8")


def format_text(text, path=None, labels=None, *, align_instance_columns=False):
    if not isinstance(align_instance_columns, bool):
        raise ValueError("align_instance_columns 应为布尔值")
    # 预处理分支可能含非活动源码；保留无法完整解析的条件段和宏。
    if re.search(r"(?m)^\s*`(?:ifdef|ifndef|elsif|else|endif)\b", text):
        # 完整模块分支可独立排版。模块内部宏分支须保持预处理上下文。
        chunks = re.split(r"(?m)^([ \t]*`(?:ifdef|ifndef|elsif|else|endif)\b[^\n]*\n?)", text)
        for index in range(0, len(chunks), 2):
            if not chunks[index].strip():
                continue
            try:
                branch = parse_text(chunks[index], path)
            except ValueError:
                return text
            if not _modules(branch):
                return text
            chunks[index] = format_text(chunks[index], path, labels, align_instance_columns=align_instance_columns)
        return "".join(chunks)
    if re.search(r"`(?!timescale\b|default_nettype\b)", text):
        return text
    text, _ = region_text(text, path, labels)
    tree = parse_text(text, path)
    split = _split_plain_declarations(text, tree)
    if split != text:
        text = split
        tree = parse_text(text, path)
    modules = _modules(tree)
    if not modules:
        return text
    data = text.encode("utf-8")
    module_names = {m.header.moduleKeyword.location.offset: m.header.name.valueText for m in modules}
    header_ends = set()
    named_begins, block_name_ends, subroutine_headers = set(), set(), set()
    case_headers = set()
    literal_continuations = set()
    binary_parens = set()
    compact_statements = set()
    group_starts = set()
    process_starts, process_ends, layout_members = set(), set(), set()
    mapping_opens, mapping_closes, mapping_commas, instance_names = set(), set(), set(), set()
    for owner, _, commas in _named_mapping_lists(tree):
        mapping_opens.add(owner.openParen.location.offset)
        mapping_closes.add(owner.closeParen.location.offset)
        mapping_commas.update(commas)
        if owner.kind.name == "ParameterValueAssignment":
            first_instance = owner.parent.instances[0]
            instance_names.add(first_instance.sourceRange.start.offset)
    def record_layout(node):
        if isinstance(node, syntax.SyntaxNode):
            # pyslang uses BinaryExpressionSyntax for assignments too, including <=.
            if (isinstance(node, syntax.BinaryExpressionSyntax)
                    and not node.kind.name.endswith("AssignmentExpression")
                    and node.right.kind.name == "ParenthesizedExpression"):
                binary_parens.add(node.right.getFirstToken().location.offset)
            if node.kind.name in {"GenerateBlock", "SequentialBlockStatement"}:
                name = getattr(node, "beginName", None) or getattr(node, "blockName", None)
                if name:
                    named_begins.add(node.begin.location.offset)
                    block_name_ends.add(name.name.location.offset)
            if node.kind.name in {"FunctionDeclaration", "TaskDeclaration"}:
                subroutine_headers.add(node.semi.location.offset)
            if node.kind.name == "AlwaysBlock":
                process_starts.add(node.sourceRange.start.offset)
                process_ends.add(node.getLastToken().location.offset)
            if node.kind.name in {"DataDeclaration", "NetDeclaration", "ContinuousAssign", "AlwaysBlock"}:
                layout_members.add(node.sourceRange.start.offset)
            if node.kind.name == "CaseStatement":
                case_headers.add(node.closeParen.location.offset)
            elif node.kind.name == "IntegerVectorExpression":
                if node.size:
                    literal_continuations.add(node.base.location.offset)
                literal_continuations.add(node.value.location.offset)
            elif node.kind.name in {"ConditionalStatement", "ForLoopStatement", "LoopStatement"}:
                if node.statement.kind.name == "ExpressionStatement":
                    compact_statements.add(node.statement.sourceRange.start.offset)
            if node.kind.name in REGIONS or node.kind.name in {
                "StandardCaseItem", "DefaultCaseItem", "FunctionDeclaration",
                "TaskDeclaration", "InitialBlock", "GenerateRegion",
            }:
                group_starts.add(node.sourceRange.start.offset)
    tree.root.visit(record_layout)
    for module in modules:
        header_ends.add(module.header.semi.location.offset)
    lines = []
    depth = parens = brackets = cursor = 0
    line = prev = ""
    header = False
    in_mapping = False
    comment_columns = [48]

    def flush():
        nonlocal line
        if line:
            lines.append("\t" * depth + line.rstrip())
            line = ""

    tokens = source_tokens(tree)
    first_module = modules[0].header.moduleKeyword.location.offset
    preamble = data[:first_module].decode("utf-8")
    first_header = bool(MODULE_HEADER.search(preamble))
    if first_header:
        # The existing file header owns its spacing, metadata and revision history.
        lines.extend(preamble.splitlines())
        cursor = first_module
    for index, token in enumerate(tokens):
        word = token.rawText
        offset = token.location.offset
        if offset < cursor:
            continue
        # Inherit the enclosing banner on entry and restore it when leaving a block.
        del comment_columns[depth + 1:]
        if len(comment_columns) <= depth:
            comment_columns.append(comment_columns[-1])
        gap = data[cursor:offset].decode("utf-8")
        cursor = offset + len(word.encode("utf-8"))
        module_name = module_names.get(offset)
        own_header = offset == first_module and first_header
        if gap.strip():
            flush()
            inline = re.match(r"^[ \t]*(//[^\r\n]*)", gap)
            if inline and lines and prev:
                pad = max(1, comment_columns[-1] - _display_width(lines[-1]))
                lines[-1] += " " * pad + inline[1]
                gap = gap[inline.end():]
        if module_name is not None and MODULE_HEADER.search(gap):
            # 只认本次 module 前的头部；保全中英字段、历史行和空行。
            lines.extend(re.sub(r"^[ \t]*(?:\r\n|\n|\r)", "", gap, count=1).splitlines())
            own_header = True
            gap = ""
        leading = gap.splitlines()
        has_banner = any(REGION_BANNER.fullmatch(raw.strip()) for raw in leading)
        adjacent_process = offset in process_starts and index > 0 and tokens[index - 1].location.offset in process_ends
        explicit_gap = offset in layout_members and re.search(r"\n[ \t\r]*\n", gap)
        if not has_banner and (adjacent_process or explicit_gap or
                               (offset in group_starts and any(raw.lstrip().startswith("//") for raw in leading))):
            if lines and lines[-1] and not lines[-1].lstrip().startswith("//"):
                lines.append("")
        for raw in leading:
            comment = raw.strip()
            if REGION_BANNER.fullmatch(comment):
                comment_columns[-1] = _display_width("\t" * depth + comment[:-2])
                after_block_name = index > 0 and tokens[index - 1].location.offset in block_name_ends
                if (not header or prev == ",") and not after_block_name and lines and lines[-1]:
                    lines.append("")
            if comment and not comment.startswith("// ---- RVG /"):
                lines.append(("\t" * depth if comment.startswith("//") else "") + raw.lstrip())
        if (offset in process_starts and re.search(r"\n[ \t\r]*\n[ \t\r]*$", gap)
                and leading and gap.strip() and not REGION_BANNER.fullmatch(gap.rstrip().splitlines()[-1].strip())):
            lines.append("")
        if word in CLOSE:
            flush()
            depth = max(0, depth - 1)
        if module_name is not None:
            flush()
            header = True
            comment_columns[-1] = 48
            if not own_header:
                if lines and lines[-1]:
                    lines.append("")
                lines.extend(_header(module_name))
                lines.append("")
        if offset in mapping_closes or (header and word == ")" and parens == 1):
            flush()
            depth = max(0, depth - 1)
        if offset in mapping_closes:
            in_mapping = False
        elif offset in mapping_opens:
            in_mapping = True
        if header and word == "(" and parens == 0 and prev != "#":
            flush()
        # 转义标识符的结束空格具有词法意义。
        join = word not in {";", ",", ")", "]", ".", ":", "}"} and prev not in {"(", "[", ".", "{", "#", "@", ":"}
        if word == "(":
            join = offset in binary_parens
        elif (word == "@" and prev == "always") or (word == "begin" and prev == ")"):
            join = False
        if word == "[":
            join = prev in {"input", "output", "inout", "reg", "wire", "signed", "function", "automatic", "parameter", "localparam"}
        if offset in instance_names or offset in literal_continuations:
            join = False
        if offset in compact_statements or (prev in {"!", "~"} and token.kind.name in {"Identifier", "IntegerLiteral"}):
            join = False
        if prev.startswith("\\"):
            join = True
        if line and join and not in_mapping and len(line.expandtabs(4)) + len(word) > 100 and word in {"+", "-", "&&", "||", "&", "|", "^"}:
            flush()
        line += (" " if line and join else "") + word
        if word == "(":
            parens += 1
            if offset in mapping_opens or (header and parens == 1):
                flush()
                depth += 1
        elif word == ")":
            parens -= 1
        elif word == "[":
            brackets += 1
        elif word == "]":
            brackets -= 1
        if offset in mapping_commas or (word == "," and header and parens == 1 and not brackets):
            flush()
        if offset in header_ends:
            flush()
            depth += 1
            header = False
        elif ((word in OPEN and offset not in named_begins) or offset in block_name_ends
              or offset in subroutine_headers or offset in case_headers):
            flush()
            depth += 1
        elif word in CLOSE or (word == ";" and parens == 0):
            following = tokens[index + 1].rawText if index + 1 < len(tokens) else ""
            if word != "end" or following != "else":
                flush()
        prev = word
    flush()
    tail = data[cursor:].decode("utf-8").strip()
    if tail:
        lines.extend(tail.splitlines())
    candidate = "\n".join(lines).rstrip() + "\n"
    candidate_tree = parse_text(candidate, path)
    if align_instance_columns:
        candidate = _align_mapping_columns(candidate, candidate_tree)
        candidate_tree = parse_text(candidate, path)
    if not tree.root.isEquivalentTo(candidate_tree.root):
        raise ValueError("格式化候选的语法结构发生变化")
    return candidate


def replace_source(path, raw, updated):
    """Replace an unchanged source atomically, preserving its permissions."""
    if path.is_symlink():
        raise ValueError("拒绝替换符号链接")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
    try:
        temp.write_bytes(updated)
        temp.chmod(stat.S_IMODE(path.stat().st_mode))
        if path.read_bytes() != raw:
            raise ValueError("源文件在格式化过程中已修改")
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def format_file(path, write=False, regions_only=False, *, labels=None, align_instance_columns=False):
    path = Path(path)
    raw = path.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    before = raw.decode("utf-8-sig")
    def render(source):
        if regions_only:
            return region_text(source, path, labels)[0]
        return format_text(source, path, labels, align_instance_columns=align_instance_columns)
    result = render(before)
    if render(result) != result:
        raise ValueError("二次格式化结果不稳定")
    if "\r\n" in before and "\n" not in before.replace("\r\n", ""):
        result = result.replace("\r\n", "\n").replace("\n", "\r\n")
    if write and result != before:
        replace_source(path, raw, result.encode("utf-8-sig" if bom else "utf-8"))
    return before, result


if __name__ == "__main__":
    import sys
    from verilog_generator.__main__ import main
    sys.exit(main(["format", *sys.argv[1:]]))

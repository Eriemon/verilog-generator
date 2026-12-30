"""Declaration-only width normalization and column layout for the Verilog formatter."""
import re

from pyslang import syntax
from verilog_generator.formatting.regions import display_width

STYLES = ("compact", "relaxed")


def _declarations(tree):
    """Use syntax nodes to exclude selects, unpacked dimensions and inherited ANSI names."""
    result = []

    def collect(node):
        if not isinstance(node, syntax.SyntaxNode):
            return
        kind = node.kind.name
        if kind in {"ImplicitAnsiPort", "PortDeclaration"}:
            if not getattr(node.header, "direction", None) or not node.header.direction.valueText:
                return
            dtype = node.header.dataType
            category = "port"
        elif kind in {"DataDeclaration", "NetDeclaration", "ParameterDeclaration"}:
            if kind == "NetDeclaration" and node.netType.rawText != "wire":
                return
            dtype = node.type
            category = "param" if kind == "ParameterDeclaration" else "signal"
        else:
            return
        if category != "param" and dtype.kind.name not in {"RegType", "ImplicitType"}:
            return
        decl = node.declarator if kind == "ImplicitAnsiPort" else node.declarators[0]
        dims = getattr(dtype, "dimensions", ())
        if len(dims) <= 1 and hasattr(decl, "name"):
            result.append((category, node, decl.name, dims[0] if dims else None))

    tree.root.visit(collect)
    return result


def _compact_range(width):
    """Fold only plain positive decimal widths of the form [N - 1:0]."""
    match = re.fullmatch(r"\[\s*([1-9]\d{0,9})\s*-\s*1\s*:\s*0\s*\]", width)
    if match and int(match[1]) <= 2147483647:
        return f"[{int(match[1])-1}:0]"
    return width


def canonical_widths(text, tree):
    """Canonicalize only ordinary bit declarations and literal zero-based widths."""
    data = text.encode("utf8")
    edits = []
    for category, node, name, dim in _declarations(tree):
        if dim is None:
            if category != "param":
                delay = getattr(node, "delay", None)
                pos = delay.sourceRange.start.offset if delay else name.location.offset
                edits.append((pos, pos, b"[0:0] "))
        else:
            start, end = dim.sourceRange.start.offset, dim.sourceRange.end.offset
            original = data[start:end].decode("utf8")
            canonical = _compact_range(original)
            if canonical != original:
                edits.append((start, end, canonical.encode()))
    if not edits:
        return text
    parts = []
    cursor = 0
    for start, end, replacement in edits:
        parts.extend((data[cursor:start], replacement))
        cursor = end
    return (b"".join(parts) + data[cursor:]).decode("utf8")


def _ranges(widths):
    """Pad the width field, leaving ascending and offset bounds in their original order."""
    terms = []
    for width in widths:
        plain = re.fullmatch(r"\[(0|[1-9]\d{0,9}):0\]", width)
        symbolic = re.fullmatch(r"\[(.+?)\s*-\s*1\s*:\s*0\]", width)
        if plain and int(plain[1]) < 2147483647:
            terms.append(str(int(plain[1]) + 1))
        elif symbolic:
            terms.append(symbolic[1])
        else:
            terms.append("")
    pad = max(8, max(map(display_width, terms)) + 1)
    return ["[" + term + " " * (pad-display_width(term)) + "- 1 : 0]" if term
            else re.sub(r"\s*:\s*", " : ", width) for width, term in zip(widths, terms)]


def _place(lines, rows):
    """Keep each group at its banner column or shift the entire comment column right."""
    anchor = max(max(display_width(code) + 1, col) for _, code, col, _ in rows)
    for i, code, _, note in rows:
        lines[i] = code + (" " * (anchor - display_width(code)) + note if note else "")


def relaxed_declarations(lines, tree):
    groups = []
    for category, node, name, dim in _declarations(tree):
        first = node.getFirstToken()
        i = tree.sourceManager.getLineNumber(first.location) - 1
        line = lines[i]
        indent = line[:len(line)-len(line.lstrip())]
        if not first.rawText or not line.lstrip().startswith(first.rawText) or "/*" in line or '"' in line.partition("//")[0]:
            continue
        # The canonical formatter places a single declaration on each eligible line.
        if tree.sourceManager.getLineNumber(name.location) - 1 != i or getattr(node, "delay", None):
            continue
        end = len(indent) + name.location.offset - first.location.offset
        head = line.encode("utf8")[len(indent):end].decode()
        width = str(dim).strip() if dim is not None else ""
        if not head.endswith(width + " ") or not line.startswith(indent + head + name.rawText):
            continue
        prefix = head[:len(head)-len(width)-1].split()
        rest, sep, comment = line[len(indent+head):].partition("//")
        if category == "port" and len(prefix) == 2 and prefix[1] in {"signed", "unsigned"}:
            prefix.insert(1, "")
        if len(prefix) > 3 or (category == "signal" and not rest.rstrip().endswith((",", ";"))):
            continue
        key = (category, indent)
        if not groups or groups[-1][0] != key or groups[-1][1][-1][0] + 1 != i:
            groups.append((key, []))
        groups[-1][1].append((i, prefix, width, rest.rstrip(), display_width(line.partition("//")[0]) if sep else 0, sep+comment))
    for (category, indent), group in groups:
        widths = _ranges([r[2] for r in group])
        size = max(map(display_width, widths))
        count = max(len(r[1]) for r in group)
        columns = [max(8, max((len(r[1][k])+1 for r in group if k < len(r[1])), default=0)) for k in range(count)]
        names = max(len(r[3].partition(" = ")[0]) for r in group) if category == "param" else 0
        rows = []
        for (i, prefix, _, rest, col, note), width in zip(group, widths):
            fields = "".join((prefix[k] if k < len(prefix) else "").ljust(n) for k, n in enumerate(columns))
            if names and " = " in rest:
                name, value = rest.split(" = ", 1)
                rest = name.ljust(names) + " = " + value
            code = indent + fields + (width.ljust(size) + " " if size else "") + rest
            rows.append((i, code, col, note))
        _place(lines, rows)


def mapping_layout(lines, tree, groups, relaxed):
    """Limit column and standard port-comment changes to named instance mappings."""
    for owner, entries, _ in groups:
        indices = [tree.sourceManager.getLineNumber(e.dot.location)-1 for e in entries]
        parsed = [re.fullmatch(r"(\t*)(\.\S+?)\((.*?)\)(,?)( *)(//.*)?", lines[i]) for i in indices]
        if not all(parsed):
            continue
        if relaxed and owner.kind.name == "HierarchicalInstance":
            start = tree.sourceManager.getLineNumber(owner.openParen.location)-1
            lines[start] = re.sub(r"^(\t*)\)(\S+)\($", r"\1) \2 (", lines[start])
            lines[start] = re.sub(r"(?<!\s)\($", " (", lines[start])
        name_size = max(12, max(len(m[2]) for m in parsed)+1)
        value_size = max(len(m[3]) for m in parsed)
        notes = [m[6] or "" for m in parsed]
        labels = [re.fullmatch(r"// (input|output|inout)\s*(\[[^\n]+?\])?，(.+)", s) for s in notes]
        ranges = [_compact_range(m[2] or "[0:0]") if m else "" for m in labels]
        if relaxed:
            ranges = _ranges(ranges)
        else:
            ranges = [re.sub(r"(?<=[\w\])])\s*-\s*1:", " - 1:", re.sub(r"\s*:\s*", ":", w)) for w in ranges]
        rows = []
        for i, m, label, width, note in zip(indices, parsed, labels, ranges, notes):
            if label:
                direction = label[1].ljust(6) if relaxed else label[1]
                note = f"// {direction} {width}，{label[3]}"
            if relaxed:
                code = m[1] + m[2].ljust(name_size) + "( " + m[3].ljust(value_size) + " )" + m[4]
            else:
                code = lines[i].partition("//")[0].rstrip()
            rows.append((i, code, display_width(lines[i].partition("//")[0]) if note else 0, note))
        if relaxed:
            _place(lines, rows)
        else:
            for i, code, col, note in rows:
                if note:
                    lines[i] = code + " " * max(1, col - display_width(code)) + note

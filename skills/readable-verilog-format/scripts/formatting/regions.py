"""依据显示列和语法节点定位 Verilog 区域标题。"""
import re
import unicodedata
from collections import Counter

from pyslang import syntax
from verilog_generator.rtl.parse import source_tokens


BANNER = re.compile(r"//\s*-+\s*(?P<title>[^/\s-](?:.*?[^/\s-])?)\s*-+(?://)?")
REGIONS = {"ParameterDeclarationStatement": "配置参数区域", "DataDeclaration": "内部信号",
           "NetDeclaration": "其他信号", "ContinuousAssign": "其他信号连线",
           "AlwaysBlock": "主要任务处理区域", "HierarchyInstantiation": "模块实例化区域",
           "GenvarDeclaration": "生成索引", "GenerateRegion": "生成区域",
           "FunctionDeclaration": "局部函数区域", "TaskDeclaration": "局部任务区域"}
ALIASES = {"参数": "配置参数区域", "状态编码": "状态参数区域", "一般连线": "其他信号连线",
           "模块实例": "模块实例化区域", "输出信号处理": "输出信号处理区域"}
DECLARATIONS = {"DataDeclaration", "NetDeclaration"}
OWNERS = {**{s: DECLARATIONS for s in ("内部信号", "其他信号", "寄存器信号", "状态机信号", "计数信号",
                                       "标志信号", "输出信号", "译码信号", "编码信号", "模块实例化信号")},
          **{s: {"ParameterDeclarationStatement"} for s in ("配置参数区域", "状态参数区域")},
          **{s: {"ContinuousAssign"} for s in ("其他信号连线", "输出信号连线")},
          "模块实例化区域": {"HierarchyInstantiation"}, "局部函数区域": {"FunctionDeclaration"},
          "局部任务区域": {"TaskDeclaration"}, "生成区域": {"GenerateRegion"}, "生成索引": {"GenvarDeclaration"}}
ALIASES.update({title + "区域": title for title in OWNERS if not title.endswith("区域")})
OWNERS["寄存器信号"] = {"DataDeclaration"}
ORDER = {**{s: 2 for s in OWNERS if OWNERS[s] == DECLARATIONS},
         "寄存器信号": 2,
         "配置参数区域": 0, "状态参数区域": 1, "其他信号连线": 3, "输出信号连线": 4,
         "输出信号处理区域": 5, "状态机区域": 6, "状态任务处理区域": 7,
         "主要任务处理区域": 8, "模块实例化区域": 9, "参数检查区域": 10}


ENGLISH_TITLES = {
    "全局信号": "Global signals", "用户接口": "User interface", "AXIS接口": "AXI Stream interface",
    "局部函数区域": "Local functions", "局部任务区域": "Local tasks", "初始化区域": "Initialization",
    "生成索引": "Generate indices", "生成区域": "Generate constructs",
    "整数变量": "Integer variables", "实数变量": "Real variables",
    "配置参数区域": "Configuration parameters", "状态参数区域": "State encodings",
    "内部信号": "Internal signals", "其他信号": "Other signals", "寄存器信号": "Registers",
    "状态机信号": "State signals", "计数信号": "Counters", "标志信号": "Flags", "输出信号": "Output signals",
    "译码信号": "Decoder signals", "编码信号": "Encoder signals", "模块实例化信号": "Instance signals",
    "其他信号连线": "Internal connections", "输出信号连线": "Output connections", "输出信号处理区域": "Output logic",
    "状态机区域": "State machine", "状态任务处理区域": "State tasks", "主要任务处理区域": "Main logic",
    "模块实例化区域": "Module instances", "参数检查区域": "Parameter checks",
}


class MissingRegionTitle(ValueError):
    """A custom language needs the name of a region used by this module."""


def region_labels(language, translations):
    if language == "English":
        labels = ENGLISH_TITLES.copy()
    elif language == "Chinese":
        labels = {key: key for key in ENGLISH_TITLES}
    else:
        labels = {}
    if not isinstance(translations, dict):
        raise ValueError("region_titles 应为标准标题到所选语言标题的映射")
    for key, title in translations.items():
        if not isinstance(title, str) or not title.strip() or len(title.splitlines()) != 1:
            raise ValueError(f"无效的区域译名: {key}")
        title = title.strip()
        if not isinstance(key, str) or not key.strip() or not BANNER.fullmatch(banner(title)) or title.startswith(("/", "-")) or title.endswith(("/", "-")):
            raise ValueError(f"无效的区域标题映射: {key} -> {title}")
        labels[key] = title
    reverse = {v: k for k, v in ENGLISH_TITLES.items()}
    for key, title in labels.items():
        if reverse.get(title, key) != key or (title in ENGLISH_TITLES and title != key) or ALIASES.get(title, key) != key:
            raise ValueError(f"区域译名对应多个分区: {title}")
        reverse[title] = key
    return labels


def display_width(text):
    column = 0
    for char in text:
        if char == "\t":
            column += 4 - column % 4
        elif not unicodedata.combining(char):
            column += 2 if unicodedata.east_asian_width(char) in {"W", "F"} else 1
    return column


def banner(title):
    title = title.replace("\t", " ")
    padding = max(4, 46 - 4 - display_width(title))
    return "//" + "-" * ((padding + 1) // 2) + title + "-" * (padding // 2) + "//"


def member_regions(module):
    """Yield each entity with its lexical scope so groups do not leak across blocks."""
    outputs = set()
    direction = ""
    for port in getattr(module.header.ports, "ports", ()) or ():
        if hasattr(port, "declarator") and hasattr(port.header, "direction"):
            direction = port.header.direction.valueText or direction
            if direction == "output":
                outputs.add(port.declarator.name.valueText)
    for member in module.members:
        if member.kind.name == "PortDeclaration" and member.header.direction.valueText == "output":
            outputs.update(d.name.valueText for d in member.declarators if hasattr(d, "name"))
    entities = []
    scope_outputs = {}
    def collect(scope):
        if not isinstance(scope, syntax.SyntaxNode):
            return
        if scope.kind.name in {"ModuleDeclaration", "GenerateRegion", "GenerateBlock"}:
            members = scope.members
        elif scope.kind.name in {"FunctionDeclaration", "TaskDeclaration", "SequentialBlockStatement"}:
            members = scope.items
        else:
            return
        visible_outputs = outputs
        if scope is not module:
            parent = scope.parent
            while parent is not None and parent.sourceRange.start.offset not in scope_outputs:
                parent = parent.parent
            if parent is not None:
                visible_outputs = scope_outputs[parent.sourceRange.start.offset]
            shadowed = {d.name.valueText for item in members for d in getattr(item, "declarators", ())
                        if hasattr(d, "name")}
            visible_outputs = visible_outputs - shadowed
        scope_outputs[scope.sourceRange.start.offset] = visible_outputs
        for member in members:
            kind = member.kind.name
            title = REGIONS.get(kind)
            if kind == "DataDeclaration":
                title = {"reg": "寄存器信号", "integer": "整数变量", "real": "实数变量"}.get(
                    member.type.getFirstToken().valueText, title)
            if kind == "ContinuousAssign":
                targets = [a.left.getFirstToken().valueText for a in member.assignments if hasattr(a, "left")]
                if targets and all(name in visible_outputs for name in targets):
                    title = "输出信号连线"
            entities.append((member, title, scope.sourceRange.start.offset))
    module.visit(collect)
    return entities


def port_regions(module):
    """Infer visible interface boundaries without changing positional bindings."""
    ports = []
    for port in getattr(module.header.ports, "ports", ()) or ():
        if not hasattr(port, "getFirstToken"):
            continue
        name = getattr(getattr(port, "declarator", None), "name", None)
        if name is None:
            name = getattr(port, "name", None) or getattr(getattr(port, "expr", None), "name", None)
        parts = re.sub(r"^(?:i|o|io)_", "", name.valueText.lower() if name else "").split("_")
        ports.append((port, parts))
    stems = Counter(parts[0] for _, parts in ports if len(parts) > 1)
    for port, parts in ports:
        role = parts[-2] if len(parts) > 1 and parts[-1] == "n" else parts[-1]
        if role in {"clk", "aclk", "clock", "rst", "rstn", "arst", "arstn", "reset", "resetn", "areset", "aresetn"}:
            title = "全局信号"
        elif parts[0] == "axis":
            title = "AXIS接口"
        elif len(parts) > 2 and parts[0] in {"s", "m"} and parts[1] in {"axi", "axis", "axil"}:
            title = "_".join(parts[:2]).upper()
        elif len(parts) > 1 and stems[parts[0]] > 1 and parts[0].isascii() and parts[0].isalnum():
            title = parts[0].upper()
        else:
            title = "用户接口"
        yield port, title


def needs_region(kind, inferred, previous, active):
    generic = {"寄存器信号", "其他信号", "内部信号"}
    return inferred and inferred != previous and not (
        kind in DECLARATIONS and previous in generic and active not in generic)


def plan(tree, data, modules, labels=None):
    """返回注释字节编辑和原件诊断；不移动任何语法实体。"""
    localized = {}
    if labels is not None:
        localized.update({v: k for k, v in ENGLISH_TITLES.items()})
        localized.update({v: k for k, v in labels.items()})

    def heading(title):
        if labels is not None and (title in ENGLISH_TITLES or title in labels):
            if title not in labels:
                raise MissingRegionTitle(f"请在规格 region_titles 中补充区域「{title}」的译名")
            title = labels[title]
        return banner(title).encode()

    owners, spans, ends = {}, [], set()
    for module in modules:
        spans.append((module.header.moduleKeyword.location.offset, module.endmodule.location.offset))
        ends.add(module.endmodule.location.offset)
        owners.update({p.getFirstToken().location.offset: ("Port", title, module.header.semi.location.offset)
                       for p, title in port_regions(module)})
        owners.update({m.sourceRange.start.offset: (m.kind.name, title, scope) for m, title, scope in member_regions(module)})
    edits, issues = [], []
    newline = b"\r\n" if b"\r\n" in data else b"\n"
    scopes = {}
    def issue(at, rule, message):
        issues.append({"line": data.count(b"\n", 0, at) + 1, "rule": rule, "message": message})
    for token in source_tokens(tree):
        at = token.location.offset
        if not any(start < at <= end for start, end in spans):
            continue
        kind, inferred, scope = owners.get(at, (None, None, None))
        previous, active, last_ordered = scopes.get(scope, (None, None, None))
        trivia = [(t.kind.name, t.getRawText().encode("utf-8")) for t in token.trivia]
        pos = at - sum(len(raw) for _, raw in trivia)
        group_start = None
        titles = []
        for category, raw in trivia:
            start = pos
            pos += len(raw)
            if category != "LineComment" or data[start:pos] != raw:
                if category not in ("EndOfLine", "Whitespace"):
                    group_start = None
                continue
            line = data.rfind(b"\n", 0, start) + 1
            if data[line:start].strip():
                if BANNER.fullmatch(raw.decode().rstrip()):
                    issue(start, "region.position", "区域标题应独占一行；请确认它属于前一实体还是后一实体")
                continue
            match = BANNER.fullmatch(raw.decode().rstrip())
            if not match:
                if re.match(rb"//\s*(synopsys|synthesis|verilator|pragma)\b", raw, re.I):
                    group_start = None
                    continue
                if group_start is None:
                    group_start = line
                continue
            title = localized.get(match["title"], match["title"])
            canonical = ALIASES.get(title, title)
            if inferred and ((title == "连续赋值" and kind == "ContinuousAssign") or
                             (title == "过程逻辑" and kind == "AlwaysBlock") or
                             (title == "内部信号" and kind in DECLARATIONS) or
                             (title == "输出信号" and inferred == "输出信号连线")):
                canonical = inferred
            wanted = heading(canonical)
            code_indent = data[data.rfind(b"\n", 0, at) + 1:at]
            indent = data[line:start]
            if not code_indent.strip() and at not in ends and indent != code_indent:
                issue(start, "region.indent", "标题缩进应与所属实体一致")
                indent = code_indent
            if wanted != raw:
                issue(start, "region.banner", wanted.decode())
            if group_start is not None and not titles and all(l.strip().startswith(b"//") for l in data[group_start:line].splitlines()):
                issue(start, "region.position", "标题应位于首组说明之前")
                edits.extend([(group_start, group_start, indent + wanted + newline),
                              (line, data.index(b"\n", pos) + 1, b"")])
            elif raw != wanted or indent != data[line:start]:
                edits.append((line, pos, indent + wanted))
            titles.append(canonical)
        if at in ends:
            if titles:
                issue(at, "region.empty", "endmodule 前的标题没有所属实体")
            continue
        if kind is None:
            continue
        if len(titles) > 1:
            issue(at, "region.empty", "同一实体前有多个区域标题")
        if titles:
            active = titles[-1]
            if kind != "Port" and active in OWNERS and kind not in OWNERS[active]:
                issue(at, "region.owner", f"{active} 下的 {kind} 归属不符，请核对源码位置")
            elif kind != "Port" and active == "输出信号连线" and inferred != active:
                issue(at, "region.owner", "此连续赋值未被识别为输出的直接驱动，请核对目标")
        elif needs_region(kind, inferred, previous, active):
            title = heading(inferred)
            line = data.rfind(b"\n", 0, at) + 1
            anchor = group_start if group_start is not None else line
            indent = re.match(rb"[ \t]*", data[line:at]).group()
            if group_start is None and data[line:at].strip():
                anchor = at
                content = newline + b"\t" + title + newline + b"\t"
            else:
                content = indent + title + newline
            issue(at, "region.missing", f"缺少区域标题 {inferred}")
            edits.append((anchor, anchor, content))
            active = inferred
        if kind != "Port" and active in ORDER:
            if last_ordered and ORDER[active] < ORDER[last_ordered]:
                issue(at, "region.order", f"{active} 位于 {last_ordered} 之后；预期在其之前。请核对此行实体及相邻声明的依赖，再局部调整。")
            last_ordered = active
        scopes[scope] = inferred, active, last_ordered
    return edits, issues

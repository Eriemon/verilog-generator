"""Check module-local documentation using the same header and region vocabulary as format."""
import re

from verilog_generator.formatting.regions import ALIASES, BANNER, DECLARATIONS, ENGLISH_TITLES, OWNERS, banner, member_regions, needs_region
from verilog_generator.formatting.render import HEADER_FIELDS
from verilog_generator.checks.structure import has_process_comment


def is_comment_rule(rule):
    return (rule.endswith(".missing_comment") or rule.startswith(("header.", "region."))
            or rule in {"port.missing_region", "port.comment_alignment", "signal.comment_alignment"})


def leading_comments(token):
    for trivia in token.trivia:
        if trivia.kind.name in {"LineComment", "BlockComment"}:
            yield trivia.getRawText()
        elif trivia.kind.name == "Directive" and trivia.syntax() is not None:
            yield from leading_comments(trivia.syntax().getFirstToken())


def header_findings(module):
    loc = module.header.moduleKeyword.location
    name = module.header.name.valueText
    comments = "\n".join(leading_comments(module.getFirstToken()))
    fields = {}
    known = {label for _, labels, _ in HEADER_FIELDS for label in labels} | {"References"}
    current = None
    for line in comments.splitlines():
        line = line.strip().removeprefix("/*").removesuffix("*/").lstrip("/* ").strip()
        match = re.match(r"^([^:：]+?)\s*[:：]\s*(.*)$", line)
        if match and match[1].strip() in known:
            current = match[1].strip()
            if current == "References":
                current = "Referrences"
            fields[current] = match[2].strip()
        elif current and line and not line.endswith("///") and not line.startswith(("Time ", "时间 ")):
            fields[current] = (fields[current] + " " + line).strip()
    if not fields:
        yield "review", "header.missing", f"模块 {name} 缺少独立的英中双语模块头", loc
        return
    for language, expected, _ in HEADER_FIELDS:
        absent = [k for k in expected if not fields.get(k)]
        if absent:
            yield "review", "header.incomplete", f"{name} {language} 模块头缺少字段或内容：{', '.join(absent)}", loc
    order = [k for _, labels, _ in HEADER_FIELDS for k in labels if k in fields]
    if list(fields) != order:
        yield "review", "header.order", f"{name} 模块头按英文段、中文段及各自模板字段顺序填写", loc
    if fields.get("Version") and fields.get("当前版本") and fields["Version"] != fields["当前版本"]:
        yield "review", "header.version", f"{name} 英中模块头的版本不一致", loc
    for key in ("Module Name", "模块名称"):
        if fields.get(key) and fields[key] != name:
            yield "review", "header.name", f"{key} 写作 {fields[key]}，当前模块为 {name}", loc
    for key in ("Description", "模块说明"):
        if fields.get(key, "").casefold() in {"todo", "tbd", "none", "待确认", "待填写", name.casefold()}:
            yield "review", "header.description", f"请为 {name} 填写 {key} 的实际用途", loc


def body_comments(module, labels=None):
    translate = {title: key for key, title in ENGLISH_TITLES.items()}
    translate.update({title: key for key, title in (labels or {}).items()})
    scopes = {}
    for node, inferred, scope in member_regions(module):
        kind = node.kind.name
        token = node.getFirstToken()
        previous, active = scopes.get(scope, (None, None))
        # A trailing comment on the preceding statement belongs to that statement.
        gap = "".join(t.getRawText() for t in token.trivia)
        headings = [line.strip() for line in gap.splitlines()[1:] if BANNER.fullmatch(line.strip())]
        titles = [BANNER.fullmatch(line)["title"] for line in headings]
        if any(line != banner(title) for line, title in zip(headings, titles)):
            yield "review", "region.banner", "区域标题应在两端使用 //，按显示列居中补齐横线", token.location
        boundary = needs_region(kind, inferred, previous, active)
        if titles:
            if len(titles) > 1:
                yield "review", "region.empty", "同一实体前有多个区域标题，请核对空区与归属", token.location
            title = translate.get(titles[-1], titles[-1])
            active = ALIASES.get(title, title)
            if active in OWNERS and kind not in OWNERS[active]:
                yield "review", "region.owner", f"区域 {active} 下的 {kind} 归属不符", token.location
        elif boundary:
            yield "review", "region.missing", f"在此声明或语句组之前补充区域标题：{inferred}", token.location
            active = inferred
        if (kind in DECLARATIONS or kind == "GenvarDeclaration") and (
                titles or boundary or re.search(r"\n[ \t\r]*\n", gap)):
            if not has_process_comment(token, line_only=True):
                yield "review", "declaration.missing_comment", "在本组声明正上方用 // 说明共同职责", token.location
        if kind == "HierarchyInstantiation" and not has_process_comment(token):
            yield "review", "instance.missing_comment", "在实例上方说明它在父模块中的职责", token.location
        scopes[scope] = inferred, active

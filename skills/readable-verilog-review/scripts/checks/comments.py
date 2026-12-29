"""Check module-local documentation using the same header and region vocabulary as format."""
import re
from urllib.parse import urlsplit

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


def valid_reference(entry):
    """Check source locators locally. Titles and attribution still need human review."""
    kinds = r"开源仓库|开源代码|仓库|repo(?:sitory)?|github|gitlab|gitee"
    value = re.sub(rf"^(?:论文|文献|paper|article|文章|{kinds})\s*[:：]\s*", "", entry, flags=re.I)
    if not value or re.fullmatch(r"todo|tbd|n/?a|pending|待确认|待补充|待填写|无|none|github|gitlab|gitee|ieee|google|"
                                 rf"paper|references?|论文|文献|{kinds}|<[^>]+>", value, re.I):
        return False
    url = re.search(r"(?:https?|ssh|git)://[^\s<>]+", value, re.I)
    if url:
        try:
            address = urlsplit(url[0])
        except ValueError:
            return False
        parts = [s for s in address.path.split("/") if s]
        hosted = address.hostname in {"github.com", "gitlab.com", "gitee.com", "bitbucket.org"}
        return bool(address.hostname and len(parts) >= (2 if hosted else 1))
    if re.match(rf"^(?:{kinds})(?=\s|[:：]|$)", entry, re.I):
        return bool(re.search(r"\bgit@[\w.-]+:[^\s/]+/[^\s]+", value))
    return not re.match(r"^(?:article|文章)\s*[:：]", entry, re.I)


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
            separator = "\n" if current in {"Referrences", "参考资料"} else " "
            fields[current] = (fields[current] + separator + line).strip()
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
    refs = [fields.get(k, "") for k in ("Referrences", "参考资料")]
    counts = []
    for value in refs:
        items = [] if value.casefold() in {"none", "无", ""} else [
            item.strip() for item in re.split(r"\n|\[\d+\]", value) if item.strip()]
        if (not items and value.casefold() not in {"none", "无", ""}) or any(not valid_reference(item) for item in items):
            yield "review", "header.references", f"{name} 请补全参考资料，论文写题名或链接，仓库写完整地址", loc
        counts.append(len(items))
    if all(refs) and counts[0] != counts[1]:
        yield "review", "header.references", f"{name} 英中参考资料条目数量不一致", loc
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

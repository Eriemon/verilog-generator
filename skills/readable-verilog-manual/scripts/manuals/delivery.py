"""核对源码说明的覆盖面，从 Markdown 发布两册及逐文件 DOC/PDF。"""
import ast
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import unquote, urlsplit

from verilog_generator.workspaces.layout import protected
from verilog_generator.manuals.metrics import expand_metrics
from verilog_generator.manuals.evidence import evidence_issues, inventory_reports, verification_note

SECTIONS = ("职责与接口", "实现与时序", "边界与失败", "复现与验证")
FENCE = r"^[ \t]*(?:`{3,}|~{3,})[^\n]*\n.*?^[ \t]*(?:`{3,}|~{3,})[ \t]*$"


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def symbols(path):
    if path.suffix.lower() == ".py":
        tree = ast.parse(path.read_bytes(), filename=str(path))
        names = []
        def visit(node, prefix=""):
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                names.append(prefix + node.name)
                prefix += node.name + "."
            for child in ast.iter_child_nodes(node):
                visit(child, prefix)
        visit(tree)
        return sorted(names)
    if path.suffix.lower() in {".v", ".sv"}:
        from pyslang import syntax
        names = set()
        def visit(node):
            if isinstance(node, syntax.ModuleDeclarationSyntax):
                names.add(node.header.name.valueText)
                for port in getattr(node.header.ports, "ports", ()) or ():
                    if hasattr(port, "declarator"):
                        names.add(port.declarator.name.valueText)
            if isinstance(node, (syntax.FunctionDeclarationSyntax,)):
                names.add(str(node.prototype.name).strip())
            if isinstance(node, (syntax.ParameterDeclarationSyntax, syntax.PortDeclarationSyntax)):
                for decl in node.declarators:
                    if hasattr(decl, "name"):
                        names.add(decl.name.valueText)
        syntax.SyntaxTree.fromFile(str(path)).root.visit(visit)
        return sorted(names)
    return []


def audit(root, inventory, prepare=False):
    docs = root / "docs"
    rows = []
    for rel in inventory:
        source = root / rel
        dest = docs / (rel + ".md")
        if not dest.resolve().is_relative_to(docs.resolve()) or protected(dest):
            raise ValueError(f"说明文档路径越界: {dest}")
        if prepare:
            dest.parent.mkdir(parents=True, exist_ok=True)
        sha = fingerprint(source)
        units = symbols(source)
        problems = []
        if not dest.is_file():
            problems.append("缺少逐文件说明")
        else:
            body = dest.read_text(encoding="utf-8-sig")
            if f"<!-- source-sha256: {sha} -->" not in body:
                problems.append("说明尚未核对当前源码摘要")
            try:
                manual_parts(body)
            except ValueError as error:
                problems.append(str(error))
            for heading in SECTIONS:
                section = re.search(rf"^## {heading}[ \t]*\r?\n(.*?)(?=^## |\Z)", body, re.M | re.S)
                prose = re.sub(r"<!--.*?-->", "", section[1], flags=re.S).strip() if section else ""
                if not prose or prose.lower() in {"todo", "tbd", "待补充", "待填写"}:
                    problems.append(f"缺少实质说明章节: {heading}")
            absent = [n for n in units if n and not re.search(r"(?<![\w$])"+re.escape(n)+r"(?![\w$])", body)]
            if absent:
                problems.append("尚未说明的源码对象: "+", ".join(absent))
        rows.append({"source": rel, "document": dest.relative_to(root).as_posix(), "sha256": sha,
                     "document_sha256": fingerprint(dest) if dest.is_file() else None,
                     "symbols": units, "issues": problems})
    return {"passed": bool(rows) and not any(r["issues"] for r in rows), "files": rows}


def compile_markdown(path, output, root, staging, *, portable=False):
    """从原文目录解析资源，复制本地图片和 WaveJSON，生成可移交的相对链接。"""
    body = path.read_text(encoding="utf-8-sig")
    def replace(m):
        image, label, raw = m.groups()
        link = raw.strip("<>")
        url = urlsplit(link)
        if url.scheme or url.netloc:
            if image:
                raise ValueError(f"离线手册需要本地图片: {link}")
            return m[0]
        if not url.path:
            return m[0]
        src = (path.parent / unquote(url.path)).resolve()
        if not src.is_relative_to(root) or not src.is_file():
            raise ValueError(f"资源缺失或越界: {path.name} -> {link}")
        if portable or image or src.suffix.lower() in {".json",".svg",".png",".jpeg",".jpg",".webp"}:
            stored = staging / "media" / (fingerprint(src)[:16] + "-" + src.name)
            stored.parent.mkdir(exist_ok=True)
            if not stored.exists():
                shutil.copyfile(src, stored)
            src = stored
        relative = Path(os.path.relpath(src, output.parent)).as_posix()
        return f"{image}[{label}](<{relative}{'#'+url.fragment if url.fragment else ''}>)"
    chunks = re.split(f"({FENCE})", body, flags=re.M|re.S)
    for i in range(0,len(chunks),2):
        chunks[i] = re.sub(r"(!?)\[([^\]\n]*)\]\((<[^>\n]+>|[^()\s]+)\)", replace, chunks[i])
    return "".join(chunks)


def manual_parts(body):
    """Validate per-source references before compiling the combined manual."""
    from verilog_generator.specs.specification import reference_list

    # A source hash may follow the final reference. Keep it in the published Markdown.
    marker = re.search(r"(?m)^<!-- source-sha256: [a-f0-9]{64} -->[ \t]*$", body)
    if marker:
        body = body[:marker.start()] + body[marker.end():]
    visible = re.sub(FENCE, lambda m: " " * len(m[0]), body, flags=re.M|re.S)
    heading = re.search(r"(?m)^## 参考资料[ \t]*$", visible)
    prose = body[:heading.start()] if heading else body
    references = body[heading.end():] if heading else ""
    if heading and not references.strip():
        raise ValueError("参考资料为空，请补充实际来源或省略该节")
    entries = reference_list(references.strip(), prose) if heading else ""
    return prose.rstrip(), entries, marker[0] if marker else ""


def manual_audit(root, inventory):
    """Separate the reader-facing design book from the per-file maintenance records."""
    check = audit(root, inventory, prepare=True)
    book = root / "docs/manual.md"
    if protected(book) or not book.resolve().is_relative_to(root.resolve()):
        raise ValueError("设计手册必须位于工程 docs 目录内，不能是链接")
    inputs = {r["source"]: r["sha256"] for r in check["files"]}
    evidence = inventory_reports(root, inputs)
    for rel in ("docs/spec/spec.json", "spec.json"):
        if (root / rel).is_file():
            inputs[rel] = fingerprint(root / rel)
    if evidence["reports"] or evidence["testbenches"] or evidence["issues"]:
        inputs["manual_evidence"] = evidence
    sha = hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()
    issues = []
    if not book.is_file():
        issues.extend(evidence["issues"])
        issues.append("请独立编写模块设计与使用手册，不能拼接逐文件说明")
    else:
        body = book.read_text(encoding="utf-8-sig")
        raw = body
        if f"<!-- design-sha256: {sha} -->" not in body:
            issues.append("请对照当前设计、规格与验证结果复核总册并更新设计摘要")
        body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
        generated = set()
        try:
            body, generated = expand_metrics(body, evidence)
            manual_parts(body)
        except ValueError as error:
            issues.append(str(error))
        visible = re.sub(FENCE, lambda m: " " * len(m[0]), body, flags=re.M|re.S)
        issues.extend(evidence_issues(evidence, visible, raw, generated))
        if not re.search(r"^# \S", visible, re.M):
            issues.append("缺少模块或工程标题")
        parts = re.split(r"^## ([^\n]+)\n", visible, flags=re.M)
        sections = {k.strip(): v.strip() for k, v in zip(parts[1::2], parts[2::2])}
        required = ["引言", "功能概述", "模块使用说明", "详细设计", "设计约束与使用限制", "结论"]
        if evidence["testbenches"] or evidence["simulation"]:
            required.append("仿真与功能验证")
        for heading in required:
            prose = re.sub(r"^#.*$", "", sections.get(heading, ""), flags=re.M).strip()
            if not prose or prose.casefold() in {"todo", "tbd", "待补充", "待填写"}:
                issues.append(f"缺少实质说明章节: {heading}")
        def has_picture(section):
            return bool(re.search(r"!\[[^\]]*\]\([^)]+\)", section))
        def has_table(section):
            return bool(re.search(r"^\|[ :|-]*-[ :|-]*\|", section, re.M))
        usage = sections.get("模块使用说明", "")
        if not has_picture(usage) or not has_table(usage):
            issues.append("模块使用说明需有接口图和接口表")
        if not has_picture(sections.get("功能概述", "")) and not has_picture(sections.get("详细设计", "")):
            issues.append("功能概述或详细设计需有硬件架构图")
        start = visible.find("## 模块使用说明")
        end = visible.find("\n## ", start + 1)
        example = body[start:end if end >= 0 else None] if start >= 0 else ""
        if not re.search(r"(?mi)^(?:`{3,}|~{3,})(?:verilog|systemverilog|sv|vhdl)\s*\n[^\n]*\S", example):
            issues.append("模块使用说明需有可用的 HDL 例化代码")
        if not (has_picture(sections.get("时序说明", "")) or has_table(sections.get("组合逻辑行为", ""))):
            issues.append("时序设计需有时序说明和波形，纯组合设计需有组合逻辑行为和输入输出表")
        for match in re.finditer(r"^### [^\n]*(?:状态机设计|状态转移|状态控制)[^\n]*\n(.*?)(?=^#{2,3} |\Z)",
                                 visible, re.M|re.S):
            if not has_picture(match[1]) or not has_table(match[1]):
                issues.append("状态控制需有状态图及状态编码或转移条件表")
    check["design_manual"] = {"document": "docs/manual.md", "sha256": sha, "issues": issues, "evidence": evidence,
                              "document_sha256": fingerprint(book) if book.is_file() else None}
    check["passed"] = check["passed"] and not issues
    return check


def compile_manuals(root, stage, rows, evidence=None):
    """Publish the authored book and each independent maintenance document."""
    manual = stage / "manual.md"
    text = compile_markdown(root / "docs/manual.md", manual, root, stage, portable=True)
    text = re.sub(r"(?m)^<!-- design-sha256: [a-f0-9]{64} -->[ \t]*$", "", text)
    body, entries, _ = manual_parts(text)
    if evidence:
        body, _ = expand_metrics(body, evidence)
        note = verification_note(evidence)
        if note:
            body = re.sub(r"(?m)^## 仿真与功能验证[ \t]*$", lambda m: m[0] + "\n\n" + note, body, count=1)
    body = re.sub(r"(?m)^<!-- report-excluded: .*?-->[ \t]*$", "", body)
    # The index identifies the chapter instead of guessing page numbers before layout.
    captions = {"图": [], "表": []}
    chapter = ""
    for line in re.sub(FENCE, "", body, flags=re.M|re.S).splitlines():
        if line.startswith("## "):
            chapter = line[3:].strip()
        caption = re.fullmatch(r"\*\*([图表]) (\d+)　(.+)\*\*", line)
        if caption:
            captions[caption[1]].append((line[2:-2], chapter))
    if sum(map(len, captions.values())) >= 4:
        title, _, rest = body.partition("\n")
        index = [title, ""]
        for kind, items in captions.items():
            if items:
                index.extend([f"| {'插图' if kind == '图' else '表格'}目录 | 所在章节 |", "|---|---|"])
                for label, where in items:
                    index.append("| " + label.replace("|", "\\|") + " | " + where.replace("|", "\\|") + " |")
                index.append("")
        body = "\n".join(index) + "\n" + rest.lstrip()
    if entries:
        body += "\n\n## 参考资料\n\n" + entries
    manual.write_text(body + "\n", encoding="utf-8")
    for row in rows:
        original = root / row["document"]
        individual = stage / (row["source"] + ".md")
        individual.parent.mkdir(parents=True, exist_ok=True)
        body, entries, marker = manual_parts(compile_markdown(original, individual, root, stage))
        local = body + ("\n\n## 参考资料\n\n" + entries if entries else "")
        individual.write_text(local + "\n\n" + marker + "\n", encoding="utf-8")


def publish_final_spec(root, archive, hashes):
    """发布稳定入口；媒体按内容寻址，三个规格文件替换失败时还原。"""
    target = root / "spec"
    if protected(target):
        raise ValueError("最终规格目录不能为链接")
    target.mkdir(exist_ok=True)
    names = ["spec.md", "spec.doc", "spec.pdf"]
    receipt = ".published.json"
    lock = target / ".publish-lock"
    lock.mkdir()
    try:
        if any(protected(target / n) for n in [*names, receipt, "media"]):
            raise ValueError("最终规格或媒体目录不能为链接")
        previous = json.loads((target/receipt).read_text(encoding="utf-8")) if (target/receipt).exists() else {}
        current = {n: hashes[n] for n in names}
        modified = []
        for name in names:
            path = target / name
            if path.exists():
                existing = fingerprint(path)
                if existing == current[name]:
                    continue
                if previous.get(name) != existing:
                    raise ValueError(f"目标规格有独立修改，请核对: {path}")
            modified.append(name)
        text = (archive/"spec.md").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory(dir=target) as tmp:
            stage = Path(tmp)
            for rel in hashes:
                if rel.startswith("media/") and (f"(<{rel}>)" in text or f"(<{rel}#" in text):
                    media = target / rel
                    if protected(media):
                        raise ValueError(f"媒体路径是链接: {media}")
                    if media.exists() and fingerprint(media) != hashes[rel]:
                        raise ValueError(f"媒体内容冲突: {media}")
                    if not media.exists():
                        media.parent.mkdir(exist_ok=True)
                        shutil.copyfile(archive/rel, stage/"asset")
                        os.replace(stage/"asset", media)
            for name in modified:
                shutil.copyfile(archive/name, stage/name)
                if (target/name).exists():
                    shutil.copyfile(target/name, stage/(name+".old"))
            (stage/receipt).write_text(json.dumps(current), encoding="utf-8")
            done = []
            try:
                for name in modified:
                    os.replace(stage/name, target/name)
                    done.append(name)
                os.replace(stage/receipt, target/receipt)
            except BaseException:
                for name in reversed(done):
                    old = stage/(name+".old")
                    if old.exists():
                        os.replace(old, target/name)
                    else:
                        (target/name).unlink()
                raise
    finally:
        lock.rmdir()
    return [str(target/name) for name in names]


def publish(root, spec_files, inventory):
    check = manual_audit(root, inventory)
    if not check["passed"]:
        return {"passed": False, "status": "write_manuals", **check}
    if not spec_files:
        raise ValueError("缺少已确认的规格 Markdown")
    release = root / "docs/release"
    if protected(release):
        raise ValueError("发布目录不能为链接")
    release.mkdir(parents=True, exist_ok=True)
    # A timed-out Word process can still hold its HTML file on Windows.
    with tempfile.TemporaryDirectory(dir=release.parent, ignore_cleanup_errors=True) as tmp:
        stage = Path(tmp)/"delivery"
        stage.mkdir()
        spec = stage/"spec.md"
        for p in spec_files:
            if not p.resolve().is_relative_to(root) or not p.is_file():
                raise ValueError(f"规格文档缺失或越界: {p}")
        spec.write_text("# RTL 设计规格\n\n" + "\n\n".join(compile_markdown(p,spec,root,stage,portable=True) for p in spec_files), encoding="utf-8")
        design = check["design_manual"]
        compile_manuals(root, stage, check["files"], design["evidence"])
        inputs = {f.relative_to(stage).as_posix():fingerprint(f) for f in sorted(stage.rglob("*")) if f.is_file()}
        linux = sys.platform.startswith("linux")
        script = Path(__file__).with_name("export_documents.sh" if linux else "export_documents.ps1")
        default_backend = "libreoffice" if linux else "word"
        backend = os.environ.get("READABLE_VERILOG_DOC_BACKEND", default_backend).lower()
        if backend == "auto":
            backend = default_backend
        renderer_inputs = [inputs, fingerprint(script), backend, design["sha256"]]
        if linux:
            renderer_inputs.append(fingerprint(script.with_name("writer_layout.py")))
        digest = hashlib.sha256(json.dumps(renderer_inputs,sort_keys=True).encode()).hexdigest()
        dest = release/digest
        expected = set(inputs)
        for name in inputs:
            if name.endswith(".md") and not name.startswith("media/"):
                expected.update(str(Path(name).with_suffix(s)).replace("\\","/") for s in (".pdf",".doc"))
        if dest.exists():
            if protected(dest):
                raise ValueError("发布版本目录不能为链接")
            manifest = json.loads((dest/"manifest.json").read_text(encoding="utf-8"))
            if (set(manifest["files"]) != expected or any(manifest["files"][p] != h for p,h in inputs.items())
                    or any(fingerprint(dest/p)!=h for p,h in manifest["files"].items())):
                raise ValueError(f"已有发布文件与回执不一致: {dest}")
        else:
            renderer = shutil.which("bash" if linux else "pwsh")
            if not renderer:
                raise ValueError("Linux 文档导出需要 Bash" if linux else "文档导出需要 PowerShell 7，以及 Microsoft Word 或 LibreOffice Writer")
            command = ([renderer, str(script), str(stage)] if linux else
                       [renderer, "-NoProfile", "-NonInteractive", "-File", str(script), "-Directory", str(stage), "-Backend", backend])
            try:
                conversion = subprocess.run(command, capture_output=True, timeout=600)
            except subprocess.TimeoutExpired as error:
                raise ValueError(f"{backend} 导出超时（600 秒）；请检查当前会话及后端进程") from error
            if conversion.returncode:
                detail = b"\n".join(part for part in (conversion.stdout, conversion.stderr) if part)
                raise ValueError(f"{backend} 导出失败：" + detail.decode("utf-8", errors="replace").strip())
            for name in inputs:
                if not name.endswith(".md") or name.startswith("media/"):
                    continue
                p=stage/name
                if not p.with_suffix(".doc").read_bytes().startswith(bytes.fromhex("D0CF11E0A1B11AE1")):
                    raise ValueError(f"无效 Word DOC: {name}")
                if not p.with_suffix(".pdf").read_bytes().startswith(b"%PDF-"):
                    raise ValueError(f"无效 PDF: {name}")
            manifest = {"design_sha256": design["sha256"],
                        "files": {f.relative_to(stage).as_posix():fingerprint(f) for f in sorted(stage.rglob("*")) if f.is_file()},
                        "sources": {r["source"]:r["sha256"] for r in check["files"]}}
            (stage/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
            for row in check["files"]:
                if fingerprint(root/row["source"]) != row["sha256"] or fingerprint(root/row["document"]) != row["document_sha256"]:
                    raise ValueError(f"导出期间源码或手册已更新，请重跑: {row['source']}")
        if (fingerprint(root / "docs/manual.md") != design["document_sha256"]
                or inventory_reports(root, {r["source"]: r["sha256"] for r in check["files"]}) != design["evidence"]):
            raise ValueError("导出期间手册或报告已变化，请先核对来源并更新总册")
        if not dest.exists():
            stage.rename(dest)
    finals = publish_final_spec(root, dest, manifest["files"])
    return {"passed": True, "status":"exported", "directory":str(dest), "final_spec":finals,
            "manual_evidence": design["evidence"],
            "documents":sorted(manifest["files"])}


if __name__ == "__main__":
    from verilog_generator.__main__ import main
    sys.exit(main(["manual", *sys.argv[1:]]))

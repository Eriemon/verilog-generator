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

SECTIONS = ("职责与接口", "实现与时序", "边界与失败", "复现与验证")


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
    chunks = re.split(r"(^[ \t]*(?:\x60{3,}|~{3,})[^\n]*\n.*?^[ \t]*(?:\x60{3,}|~{3,})[ \t]*$)", body, flags=re.M|re.S)
    for i in range(0,len(chunks),2):
        chunks[i] = re.sub(r"(!?)\[([^\]\n]*)\]\((<[^>\n]+>|[^()\s]+)\)", replace, chunks[i])
    return "".join(chunks)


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
    check = audit(root, inventory, prepare=True)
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
        manual = stage/"manual.md"
        for p in spec_files:
            if not p.resolve().is_relative_to(root) or not p.is_file():
                raise ValueError(f"规格文档缺失或越界: {p}")
        spec.write_text("# RTL 设计规格\n\n" + "\n\n".join(compile_markdown(p,spec,root,stage,portable=True) for p in spec_files), encoding="utf-8")
        chapters = []
        contents = []
        for row in check["files"]:
            original = root/row["document"]
            individual = stage/(row["source"]+".md")
            individual.parent.mkdir(parents=True, exist_ok=True)
            individual.write_text(compile_markdown(original,individual,root,stage), encoding="utf-8")
            chapters.append(compile_markdown(original,manual,root,stage))
            contents.append("- " + row["source"])
        manual.write_text("# 工程源码实现与复现手册\n\n## 源文件清单\n\n"+"\n".join(contents)+"\n\n"+"\n\n".join(chapters), encoding="utf-8")
        inputs = {f.relative_to(stage).as_posix():fingerprint(f) for f in sorted(stage.rglob("*")) if f.is_file()}
        script = Path(__file__).with_name("export_documents.ps1")
        backend = os.environ.get("READABLE_VERILOG_DOC_BACKEND", "Auto").lower()
        digest = hashlib.sha256(json.dumps([inputs, fingerprint(script), backend],sort_keys=True).encode()).hexdigest()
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
            renderer = shutil.which("pwsh")
            if not renderer:
                raise ValueError("文档导出需要 PowerShell 7，以及 Microsoft Word 或 LibreOffice Writer")
            command = [renderer, "-NoProfile", "-NonInteractive", "-File", str(script)]
            attempts = [backend]
            if sys.platform == "win32" and backend == "auto":
                attempts.append("LibreOffice")
            failures = []
            for choice in attempts:
                if failures:
                    retry = Path(tmp) / "retry"
                    for name in inputs:
                        target = retry / name
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(stage / name, target)
                    stage = retry
                try:
                    conversion = subprocess.run([*command, "-Directory", str(stage), "-Backend", choice],
                                                capture_output=True, timeout=600)
                except subprocess.TimeoutExpired:
                    failures.append(f"{choice} 导出超时（600 秒）")
                    continue
                if conversion.returncode == 0:
                    break
                output = b"\n".join(part for part in (conversion.stdout, conversion.stderr) if part)
                failures.append(f"{choice}: {output.decode('utf-8', errors='replace').strip()}")
                raise ValueError("文档导出失败: " + "\n".join(failures))
            else:
                raise ValueError("文档导出失败: " + "\n".join(failures) +
                                 f'。可在同一会话运行 pwsh -NoProfile -File "{script}" -CheckWordFolders。')
            for name in inputs:
                if not name.endswith(".md") or name.startswith("media/"):
                    continue
                p=stage/name
                if not p.with_suffix(".doc").read_bytes().startswith(bytes.fromhex("D0CF11E0A1B11AE1")):
                    raise ValueError(f"无效 Word DOC: {name}")
                if not p.with_suffix(".pdf").read_bytes().startswith(b"%PDF-"):
                    raise ValueError(f"无效 PDF: {name}")
            manifest = {"files": {f.relative_to(stage).as_posix():fingerprint(f) for f in sorted(stage.rglob("*")) if f.is_file()},
                        "sources": {r["source"]:r["sha256"] for r in check["files"]}}
            (stage/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
            for row in check["files"]:
                if fingerprint(root/row["source"]) != row["sha256"] or fingerprint(root/row["document"]) != row["document_sha256"]:
                    raise ValueError(f"导出期间源码或手册已更新，请重跑: {row['source']}")
            stage.rename(dest)
    finals = publish_final_spec(root, dest, manifest["files"])
    return {"passed": True, "status":"exported", "directory":str(dest), "final_spec":finals,
            "documents":sorted(manifest["files"])}


if __name__ == "__main__":
    from verilog_generator.__main__ import main
    sys.exit(main(["manual", *sys.argv[1:]]))

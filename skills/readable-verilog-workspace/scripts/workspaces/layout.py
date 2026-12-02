"""建立工程目录并核对人工维护的源码位置，不移动现有文件。"""
import os
from pathlib import Path

DIRECTORIES = ("rtl", "sim", "prj", "ip", "tools", "scripts", "docs", "spec", "model", "tb", "reports")
HDL = {".v", ".sv", ".vh", ".svh", ".vhd", ".vhdl"}
LAUNCHERS = {".ps1", ".psm1", ".bat", ".cmd", ".sh", ".bash", ".zsh", ".ksh", ".csh", ".fish"}
SCRIPTS = {".py", ".tcl", ".pl", ".do", ".mk"} | LAUNCHERS
NATIVE = {".c", ".cc", ".cpp", ".h", ".hpp", ".m"}
IP = {".xci", ".xcix", ".bd", ".xdc", ".sdc"}
CODE = HDL | SCRIPTS | NATIVE | IP | {".f"}
ALLOWED = {"rtl": HDL, "tb": HDL | (SCRIPTS - LAUNCHERS) | NATIVE, "model": (SCRIPTS - LAUNCHERS) | NATIVE,
           "tools": (SCRIPTS - LAUNCHERS) | NATIVE, "scripts": SCRIPTS,
           "sim": {".do", ".tcl", ".f", ".mk"}, "ip": CODE}

def protected(path):
    return path.is_symlink() or (path.exists() and getattr(path.stat(), "st_file_attributes", 0) & 0x400)

def source_issues(root, legacy, owned, extra):
    issues = []
    for p, areas in extra:
        p = Path(p).resolve()
        if not p.is_relative_to(root) or not p.is_file():
            issues.append(f"{p}: 文件缺失或不属于此工程")
            continue
        rel = p.relative_to(root)
        if rel.as_posix() not in owned or (not legacy and rel.parts[0] not in areas):
            issues.append(f"{rel}: 此源清单只接受 {'/'.join(areas)} 中的工程文件")
    return issues


def workspace(root, initialize=False, extra=()):
    root = Path(root).resolve()
    legacy = (root / "spec.json").is_file() or (root / "model.py").is_file()
    issues, owned, missing = [], set(), []
    for name in DIRECTORIES:
        path = root / name
        if protected(path) or (path.exists() and not path.is_dir()):
            issues.append(f"{name}: 目录被其他文件或链接占用")
        elif not path.is_dir():
            missing.append(name)
    if initialize and not issues:
        for name in missing:
            (root / name).mkdir(parents=True, exist_ok=True)
        missing.clear()
        for name in (*ALLOWED, "spec"):
            mirror = root / "docs" / name
            if protected(mirror) or (mirror.exists() and not mirror.is_dir()):
                issues.append(f"{mirror}: 文档目录冲突")
            else:
                mirror.mkdir(exist_ok=True)
    for name, allowed in ALLOWED.items():
        base = root / name
        if not base.is_dir() or protected(base):
            continue
        for parent, dirs, files in os.walk(base):
            folder = Path(parent)
            dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d != "__pycache__"
                             and not (folder == root / "sim" and d in {"build", "runs"}))
            for d in list(dirs):
                if protected(folder / d):
                    issues.append(f"{(folder / d).relative_to(root)}: 外部链接目录")
                    dirs.remove(d)
            for f in files:
                p = folder / f
                shebang = False
                if name == "scripts" and not p.suffix and not protected(p):
                    with p.open("rb") as stream:
                        shebang = stream.read(2) == b"#!"
                if not shebang and p.suffix.lower() not in CODE and p.name.lower() != "makefile":
                    continue
                rel = p.relative_to(root)
                if p.suffix.lower() in LAUNCHERS and name not in ("scripts", "ip"):
                    issues.append(f"{rel}: 工程启动脚本应放入 scripts/")
                elif protected(p) or (not shebang and p.suffix.lower() not in allowed and p.name.lower() != "makefile"):
                    issues.append(f"{rel}: 请核对文件归属或外部链接")
                else:
                    owned.add(rel.as_posix())
    if root.is_dir():
        for p in root.iterdir():
            if p.is_file() and (p.suffix.lower() in CODE or p.name.lower() == "makefile"):
                if p.suffix.lower() in LAUNCHERS:
                    issues.append(f"{p.name}: 工程启动脚本应放入 scripts/")
                elif legacy and not protected(p):
                    owned.add(p.name)
                else:
                    issues.append(f"{p.name}: 工程源码应归入对应目录")
            elif (p.is_dir() and not p.name.startswith(".") and p.name not in DIRECTORIES
                  and p.name not in {"__pycache__", "node_modules"} and not protected(p)):
                issues.append(f"{p.name}/: 固定布局之外的目录，请核对项目文件归属")
    for name in ("docs", "reports", "spec"):
        base = root/name
        if not base.is_dir() or protected(base):
            continue
        for parent, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if not d.startswith(".") and not protected(Path(parent)/d)
                       and not (name == "spec" and Path(parent) == base and d == "media")
                       and not (Path(parent) == base and d in {"release", "workflow"})]
            issues.extend(f"{(Path(parent)/f).relative_to(root)}: 文档或报告目录不能存放实现源码"
                          for f in files if Path(f).suffix.lower() in CODE)
    issues.extend(source_issues(root, legacy, owned, extra))
    if legacy and ((root/"docs/spec/spec.json").exists() or (root/"model/model.py").exists()):
        issues.append("新旧规格或模型入口同时存在，请选定唯一来源")
    return {"passed": not issues and not missing, "root": str(root), "legacy": legacy,
            "missing": missing, "issues": issues, "sources": sorted(owned),
            "spec": "spec.json" if legacy else "docs/spec/spec.json",
            "model": "model.py" if legacy else "model/model.py"}

if __name__ == "__main__":
    import sys
    from verilog_generator.__main__ import main
    sys.exit(main(["workspace", *sys.argv[1:]]))

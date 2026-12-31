"""打包并在一个平台目录内安装套件中的技能。"""
import argparse
from contextlib import ExitStack
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import sysconfig
import tempfile

checks = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                            "skills/readable-verilog-generator/scripts/check_environment.py"))
TOTAL = checks["TOTAL"]
MEMBERS = tuple(checks["REQUIRED"])
check_document_export = checks["check_document_export"]
RECEIPT = "RELEASE_RECEIPT.json"
INSTALL_RECORD = checks["INSTALL_RECORD"]
WINDOWS_WHEELS = Path("assets/offline/windows-x64-cp311/wheelhouse")
WINDOWS_ICARUS = Path("assets/offline/windows-x64-icarus")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def files_below(directory, preserve_environment=False):
    for parent, folders, files in os.walk(directory):
        folders[:] = sorted(f for f in folders if f not in {"__pycache__", ".codebuddy-plugin"} and
                            not (preserve_environment and Path(parent) == directory and f == ".venv"))
        for name in (*folders, *sorted(files)):
            entry = Path(parent, name)
            if entry.is_symlink() or getattr(entry.stat(), "st_file_attributes", 0) & 0x400:
                raise ValueError(f"Links and reparse points are not supported: {entry}")
            if entry.is_file():
                yield entry


def members(source):
    result = {}
    for name in MEMBERS:
        directory = checks["skill_directory"](source / "skills", name)
        result[name] = {p.relative_to(directory): p for p in files_below(directory, preserve_environment=True)}
    missing = checks["layout_issues"](source / "skills" / TOTAL)
    if missing:
        raise ValueError("Invalid skill layout: " + ", ".join(missing))
    return result


def payload_files(source, groups):
    payload = {p for group in groups.values() for p in group.values()}
    payload.update(source / "skills" / group / "README.md" for group in set(checks["VENDOR_GROUPS"].values()))
    payload.update(files_below(source / WINDOWS_ICARUS))
    for directory in ("assets/readme", "assets/examples/readme"):
        payload.update(files_below(source / directory))
    public = ("README.md", "README-EN.md", "LICENSE", "VERSION", "CITATION.cff", "CONTRIBUTING.md",
              "SECURITY.md", "pyproject.toml", "install.sh", "install.ps1", "install.bat",
              "installer.manifest.env", "tools/install_suite.py", "tools/setup_environment.py", "tools/skill_versions.py",
              "requirements.txt", "assets/readme-workflow.png",
              "docs/tools/install_suite.md", "docs/tools/setup_environment.md", "docs/tools/skill_versions.md",
              "docs/plugins/deepseek-harness/index.md", "docs/skills/vendor-topic-coverage.md")
    payload.update(source / name for name in public)
    return payload


def source_digest(path):
    # Git checkouts can have LF or CRLF. Only declared text formats use LF hashes.
    if path.suffix.lower() in {".md", ".py", ".html", ".css", ".js", ".json", ".svg", ".v", ".ps1", ".txt", ".cff",
                               ".bat", ".sh", ".env", ".toml", ".yaml", ".sv", ".tcl", ".do", ".sdc", ".mi",
                               ".al", ".aoc", ".csv", ".cwc", ".fdc", ".gprj", ".hpr", ".idf", ".ipc",
                               ".rdf", ".vcd", ".xml"} or path.name in {"LICENSE", "VERSION"}:
        return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    return digest(path)


def source_receipt(source, groups):
    paths = payload_files(source, groups)
    paths.update(files_below(source / WINDOWS_WHEELS))
    return {"skill": TOTAL, "version": (source / "VERSION").read_text().strip(), "scope": "source",
            "files": {p.relative_to(source).as_posix(): source_digest(p) for p in sorted(paths)}}


def package(source, destination, wheelhouse=None):
    payload = payload_files(source, members(source))
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temporary:
        staged = Path(temporary, "suite")
        hashes = {}
        for src in sorted(payload):
            relative = src.relative_to(source)
            target = staged / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target)
            hashes[relative.as_posix()] = digest(target)
        standard = source / WINDOWS_WHEELS
        if wheelhouse is None and not (source / "skills" / TOTAL / "wheelhouse").is_dir():
            wheelhouse = standard
        if wheelhouse is not None:
            location = WINDOWS_WHEELS if wheelhouse.resolve() == standard.resolve() else Path("skills", TOTAL, "wheelhouse")
            wheels = sorted(wheelhouse.glob("*.whl"))
            requirements = (source / "skills" / TOTAL / "requirements.txt").read_text().splitlines()
            for requirement in requirements:
                name, version = requirement.split("==")
                prefix = f"{name.replace('-', '_')}-{version}-".lower()
                if not any(w.name.lower().startswith(prefix) for w in wheels):
                    raise ValueError(f"Missing wheel for {requirement} in offline wheel directory: {wheelhouse}")
            for wheel in wheels:
                relative = location / wheel.name
                target = staged / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(wheel, target)
                hashes[relative.as_posix()] = digest(target)
        version = (staged / "VERSION").read_text().strip()
        receipt = {"skill": TOTAL, "version": version, "files": hashes}
        (staged / RECEIPT).write_text(json.dumps(receipt, indent=2), encoding="utf-8")
        if destination.exists():
            raise ValueError(f"Package directory already exists: {destination}")
        staged.rename(destination)
    return {"package": str(destination), "version": version, "files": len(hashes)}


def rtl_upgrade_source(destination, target, source, replace):
    """Identify the one supported former directory before staging an upgrade."""
    old = destination.with_name("readable-verilog-generate")
    if not os.path.lexists(old):
        return destination
    if (not old.is_dir() or old.is_symlink() or getattr(old.stat(), "st_file_attributes", 0) & 0x400
            or old.resolve().parent != destination.parent.resolve()
            or source.resolve().is_relative_to(old.resolve()) or old.resolve().is_relative_to(source.resolve())):
        raise ValueError(f"Unsafe legacy skill directory: {old}")
    entry = old / "SKILL.md"
    if not entry.is_file() or entry.resolve().parent != old.resolve():
        raise ValueError(f"Cannot identify legacy skill: check {entry}")
    header = re.match(r"\A---[ \t]*\n(.*?)^---[ \t]*(?:\n|\Z)", entry.read_text(encoding="utf-8-sig"), re.S | re.M)
    names = re.findall(r"^name:[ \t]*([^\n]*)$", header[1], re.M) if header else []
    name = re.split(r"[ \t]+#", names[0], maxsplit=1)[0].strip() if len(names) == 1 else ""
    if len(name) >= 2 and name[0] in {"'", '"'} and name[-1] == name[0]:
        name = name[1:-1]
    if old.resolve() == target.resolve():
        # A custom installation may legitimately use this directory for the dispatcher.
        if name == TOTAL:
            return destination
        raise ValueError(f"Dispatcher and legacy skill would share the same directory: {old}")
    if os.path.lexists(destination):
        raise ValueError(f"Both legacy and current skill directories exist: {old} and {destination}")
    if not replace:
        raise ValueError(f"Legacy skill exists at {old}; use the upgrade option to migrate it.")
    record = old / INSTALL_RECORD
    if os.path.lexists(record):
        if not record.is_file() or record.resolve().parent != old.resolve():
            raise ValueError(f"Invalid legacy installation record: {record}")
        try:
            files = json.loads(record.read_text(encoding="utf-8"))["files"]
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f"Invalid legacy installation record: {record}") from error
        if (name not in {old.name, destination.name} or not isinstance(files, dict)
                or not {"SKILL.md", "scripts/workflows/full.py"} <= files.keys()):
            raise ValueError(f"Installation record does not identify the RTL implementation skill: {record}")
    else:
        workflow = old / "scripts/workflows/full.py"
        if name != old.name or not workflow.is_file() or workflow.resolve().parent != old.resolve() / "scripts/workflows":
            raise ValueError(f"Cannot identify legacy skill: check the name in {entry} and the workflow at {workflow}")
    return old


def update_locked_skill(dest, staged, backup, obsolete, undo):
    """Replace only managed files in a stationary skill; journal every live change."""
    if dest.resolve() != dest.parent.resolve() / dest.name or getattr(dest.stat(), "st_file_attributes", 0) & 0x400:
        raise ValueError(f"Refusing in-place update through a link: {dest}")
    managed = json.loads((staged / INSTALL_RECORD).read_bytes())["files"]
    # Publish the receipt last, after all its payload files have been reconciled.
    managed[INSTALL_RECORD] = digest(staged / INSTALL_RECORD)
    retired_parents = {parent for rel in obsolete for parent in Path(rel).parents}
    for rel in [*obsolete, *managed]:
        path = dest / rel
        if Path(rel).anchor or ".." in Path(rel).parts or path.resolve() != dest.resolve() / rel:
            raise ValueError(f"Invalid managed path in in-place update: {path}")
        saved = backup / rel
        try:
            if rel not in managed:
                if path.is_file():
                    saved.parent.mkdir(parents=True, exist_ok=True)
                    path.replace(saved)
                    undo.callback(saved.replace, path)
                continue
            if path.is_file() and digest(path) == managed[rel]:
                continue
            if path.is_dir():
                # A managed subtree can become a single file. Remove only its
                # formerly managed ancestry; rmdir refuses any new user content.
                for parent in sorted((p for p in retired_parents if p.is_relative_to(rel)),
                                     key=lambda p: len(p.parts), reverse=True):
                    directory = dest / parent
                    directory.rmdir()
                    undo.callback(directory.mkdir)
                if path.exists():
                    raise FileExistsError(f"Directory occupies new managed file path: {path}")
            missing = []
            parent = path.parent
            while not parent.exists():
                missing.append(parent)
                parent = parent.parent
            for directory in reversed(missing):
                directory.mkdir()
                undo.callback(directory.rmdir)
            existed = path.is_file()
            if existed:
                saved.parent.mkdir(parents=True, exist_ok=True)
                # The backup must remain removable even if the live file has a
                # Windows handle that denies delete sharing (including other hard links).
                shutil.copy2(path, saved)
            (staged / rel).replace(path)
            if existed:
                undo.callback(saved.replace, path)
            else:
                undo.callback(path.unlink)
        except PermissionError as error:
            raise PermissionError(f"Cannot update installed file {path}: {error}. "
                                  "Close the application using this path or check its write permissions, then retry.") from error


def install(source, target, dry_run, replace):
    receipt = json.loads((source / RECEIPT).read_text(encoding="utf-8"))
    expected = receipt["files"]
    groups = members(source)
    source_mode = receipt.get("scope") == "source"
    if source_mode:
        actual = source_receipt(source, groups)["files"]
    else:
        actual = {p.relative_to(source).as_posix(): digest(p) for p in files_below(source) if p != source / RECEIPT}
    if actual != expected or receipt["skill"] != TOTAL or receipt["version"] != (source / "VERSION").read_text().strip():
        raise ValueError("Suite files do not match the release manifest.")
    if sysconfig.get_platform() == "win-amd64":
        for file in files_below(source / WINDOWS_ICARUS):
            groups[TOTAL][Path("offline") / file.relative_to(source / WINDOWS_ICARUS)] = file
    if (sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 11)
            and sysconfig.get_platform() == "win-amd64"):
        for wheel in (source / WINDOWS_WHEELS).glob("*.whl"):
            groups[TOTAL][Path("wheelhouse", wheel.name)] = wheel
    root = target.parent
    destinations = {name: target if name == TOTAL else root / name for name in groups}
    installed_from = destinations.copy()
    rtl = "readable-verilog-rtl-implement"
    lock = root / ".readable-verilog-install.lock"
    resolved = {dest.resolve() for dest in destinations.values()}
    if len(resolved) != len(groups) or root.resolve() in resolved or lock.resolve() in resolved:
        raise ValueError("Skill installation paths overlap each other or the transaction path.")
    for dest in destinations.values():
        final = dest.resolve()
        if final.is_relative_to(source.resolve()) or source.resolve().is_relative_to(final):
            raise ValueError(f"Skill installation path overlaps the release source: {dest}")
        if dest.is_symlink() or (dest.exists() and (not replace or not dest.is_dir())):
            raise ValueError(f"Target already exists, is not a directory, or is a link: {dest}")
    report = {"version": receipt["version"], "skills": list(groups), "root": str(root),
              "target": str(target), "dry_run": dry_run}
    if dry_run:
        previous = rtl_upgrade_source(destinations[rtl], target, source, replace)
        if previous != destinations[rtl]:
            report["migration"] = {"from": str(previous), "to": str(destinations[rtl])}
        return report
    root.mkdir(parents=True, exist_ok=True)
    lock.mkdir()
    work = Path(tempfile.mkdtemp(prefix=".readable-verilog-stage-", dir=root))
    saved, published, environments = [], [], []
    obsolete = {}
    file_undo = ExitStack()
    recovered = False
    try:
        previous = rtl_upgrade_source(destinations[rtl], target, source, replace)
        if previous != destinations[rtl]:
            installed_from[rtl] = previous
            report["migration"] = {"from": str(previous), "to": str(destinations[rtl])}
        for name, entries in groups.items():
            dest, staged = installed_from[name], work / name
            obsolete[name] = []
            if dest.exists():
                list(files_below(dest, preserve_environment=True))
                shutil.copytree(dest, staged, ignore=lambda parent, names:
                                {".venv"} if Path(parent) == dest else set())
                old_record = staged / INSTALL_RECORD
                if old_record.exists():
                    previous = json.loads(old_record.read_text(encoding="utf-8"))
                    incoming = {p.as_posix() for p in entries}
                    for rel in previous["files"]:
                        item = staged / rel
                        if Path(rel).anchor or ".." in Path(rel).parts:
                            raise ValueError("Previous installation record contains a path outside the target.")
                        if rel not in incoming and rel != INSTALL_RECORD and item.is_file():
                            item.unlink()
                            obsolete[name].append(rel)
                            directory = item.parent
                            while directory != staged and not any(directory.iterdir()):
                                directory.rmdir()
                                directory = directory.parent
            staged.mkdir(exist_ok=True)
            installed = {}
            for rel, src in entries.items():
                item = staged / rel
                item.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, item)
                installed[rel.as_posix()] = digest(item)
                verified = source_digest(item) if source_mode else installed[rel.as_posix()]
                if verified != expected[src.relative_to(source).as_posix()]:
                    raise ValueError(f"Staged file verification failed: {rel}")
            (staged / INSTALL_RECORD).write_text(json.dumps({"version": report["version"], "files": installed}), encoding="utf-8")
        for name in groups:
            dest = destinations[name]
            prior = installed_from[name]
            if prior.exists():
                try:
                    prior.rename(work / (name + ".previous"))
                except PermissionError as error:
                    if (os.name != "nt" or getattr(error, "winerror", None) not in (5, 32, 33)
                            or not replace or prior != dest):
                        raise
                    update_locked_skill(dest, work / name, work / (name + ".files"),
                                        obsolete[name], file_undo)
                    report.setdefault("updated_in_place", []).append(name)
                    continue
                saved.append(name)
                old_env = work / (name + ".previous") / ".venv"
                if old_env.exists():
                    old_env.rename(work / name / ".venv")
                    environments.append(name)
            (work / name).rename(dest)
            published.append(name)
        file_undo.pop_all()
        recovered = True
    except BaseException:
        try:
            file_undo.close()
        finally:
            for name in reversed(published):
                destinations[name].rename(work / name)
            for name in reversed(environments):
                (work / name / ".venv").rename(work / (name + ".previous") / ".venv")
            for name in reversed(saved):
                (work / (name + ".previous")).rename(installed_from[name])
        recovered = True
        raise
    finally:
        if recovered:
            shutil.rmtree(work)
            lock.rmdir()
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bundle-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--manifest-env", type=Path)
    parser.add_argument("--source", type=Path)
    builds = parser.add_mutually_exclusive_group()
    builds.add_argument("--package", type=Path)
    builds.add_argument("--write-source-receipt", action="store_true", help="refresh the source checkout installation manifest")
    parser.add_argument("--wheelhouse", type=Path, help="include local parser and dependency wheels in the release package")
    parser.add_argument("--platform", help="select a platform (interactive menu when omitted)")
    parser.add_argument("--platform-root", type=Path)
    parser.add_argument("--target-dir", type=Path)
    for flag in ("replace", "yes", "dry-run", "json"):
        parser.add_argument("--" + flag, action="store_true")
    args = parser.parse_args()
    try:
        source = (args.source or args.bundle_root).resolve()
        if args.write_source_receipt:
            if (source / ".git").exists():
                sync_versions = runpy.run_path(str(Path(__file__).with_name("skill_versions.py")))["sync_versions"]
                sync_versions(source, write=True)
            path = source / RECEIPT
            path.write_text(json.dumps(source_receipt(source, members(source)), indent=2) + "\n", encoding="utf-8")
            report = {"source_receipt": str(path)}
        elif args.package:
            report = package(source, args.package.resolve(), args.wheelhouse)
        else:
            if args.wheelhouse:
                raise ValueError("--wheelhouse requires --package")
            platforms = json.loads((source / "skills" / TOTAL / "scripts/verilog_generator/resources/platforms.json")
                                   .read_text(encoding="utf-8"))
            selected = args.platform
            if selected is None:
                if args.json or not sys.stdin.isatty():
                    raise ValueError("Specify --platform for a non-interactive installation (use -Platform with PowerShell or BAT).")
                choices = {str(i): name for i, name in enumerate(platforms, start=1)}
                for index, name in choices.items():
                    print(f"> INFO: [Install] {index}. {name}")
                try:
                    choice = input("> INFO: [Install] Select a platform by number: ").strip()
                except (EOFError, KeyboardInterrupt):
                    raise ValueError("Platform selection canceled.") from None
                if choice not in choices:
                    raise ValueError("Invalid platform number.")
                selected = choices[choice]
            platform = platforms.get(selected)
            if platform is None:
                raise ValueError(f"Unknown platform: {selected}")
            configured = os.environ.get(platform.get("environment", ""))
            home = args.platform_root or (Path(configured) if configured else Path.home() / platform["home"])
            target = args.target_dir or home / "skills" / TOTAL
            report = install(source, target.absolute(), args.dry_run, args.replace and args.yes)
            if not args.dry_run:
                target = Path(report["target"])
                report["document_export"] = check_document_export(target.parent / "readable-verilog-manual")
                environment = target / ".venv"
                report["environment"] = {"path": str(environment), "status": "not_created"}
                if environment.exists():
                    command = [sys.executable, "-B", str(target / "scripts/setup_environment.py"),
                               "--env-dir", str(environment), "--check"]
                    probe = subprocess.run(command, capture_output=True, text=True, errors="replace")
                    report["environment"]["status"] = "incomplete" if probe.returncode else "ready"
                    if probe.returncode:
                        report["environment"]["diagnostic"] = probe.stderr.strip()
                    else:
                        report["environment"]["verified_requirements"] = (target / "requirements.txt").read_text().splitlines()
        env_report = report.get("environment", {})
        status = env_report.get("status")
        if args.json:
            print(json.dumps(report))
        else:
            installation = {k: v for k, v in report.items() if k not in {"environment", "document_export"}}
            print(f"> INFO: [Install] {installation}")
            if "document_export" in report:
                documents = report["document_export"]
                level = "INFO" if documents["status"] == "detected" else "WARNING"
                print(f"> {level}: [DocumentExport] {documents['detail']}",
                      file=sys.stdout if level == "INFO" else sys.stderr)
            if status == "incomplete":
                print(f"> WARNING: [Environment] Shared environment check failed: {env_report['path']}", file=sys.stderr)
                print(env_report["diagnostic"], file=sys.stderr)
            elif status == "ready":
                verified = ", ".join(env_report["verified_requirements"])
                print(f"> INFO: [Environment] Verified {verified}. Reusing {env_report['path']}")
            elif status == "not_created":
                print(f"> INFO: [Environment] Shared environment has not been created: {env_report['path']}")
        if status in {"not_created", "incomplete"} and not args.json and sys.stdin.isatty():
            target = Path(report["target"])
            environment = target / ".venv"
            action = "Repair" if status == "incomplete" else "Create"
            while True:
                try:
                    answer = input(f"> INFO: [Install] {action} the shared environment at {environment}? [y/N] ").strip().lower()
                except (EOFError, KeyboardInterrupt):
                    answer = ""
                if answer in ("", "n", "no", "否"):
                    return int(status == "incomplete")
                if answer in ("y", "yes", "是"):
                    break
                print("> INFO: [Install] Enter y or n.")
            setup = target / "scripts/setup_environment.py"
            # 依赖安装期间避免并发升级移动这个总技能及其 .venv。
            lock = target.parent / ".readable-verilog-install.lock"
            lock.mkdir()
            try:
                result = subprocess.run([sys.executable, "-B", str(setup), "--env-dir", str(environment)])
            finally:
                lock.rmdir()
            if result.returncode:
                print(f'> ERR: [Environment] The skills are installed. Retry environment setup with: python "{setup}" --env-dir "{environment}"',
                      file=sys.stderr)
                return result.returncode
            print(f"> INFO: [Install] Shared environment check passed: {environment}")
            return 0
        return int(status == "incomplete")
    except (OSError, ValueError, KeyError, IndexError, subprocess.CalledProcessError) as error:
        print(json.dumps({"error": str(error)}) if args.json else f"> ERR: [Install] {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

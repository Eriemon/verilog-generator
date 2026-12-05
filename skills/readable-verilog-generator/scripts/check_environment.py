"""Check the installed suite and its tools without installing packages or opening Office."""
import argparse
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile

TOTAL = "readable-verilog-generator"
INSTALL_RECORD = ".readable-verilog-files.json"
BUS_FAMILIES = ("serial", "ethernet", "amba", "other", "video", "host-link", "industrial", "sampling",
                "storage", "fabric-debug")
REQUIRED = {
    TOTAL: ("scripts/verilog_generator/__main__.py", "scripts/verilog_generator/resources/platforms.json",
            "scripts/setup_environment.py", "scripts/check_environment.py", "scripts/verilog_generator/dispatch.py", "scripts/verilog_generator/orchestration.py",
            "scripts/verilog_generator/existing_rtl.py",
            "references/host-goal.md", "requirements.txt"),
    "readable-verilog-spec": ("scripts/specs/specification.py", "scripts/specs/parameter_names.py", "scripts/specs/templates/module-spec.json"),
    "readable-verilog-model": ("scripts/models/golden.py",),
    "readable-verilog-rtl-implement": ("scripts/workflows/full.py", "scripts/workflows/specification.py"),
    "readable-verilog-edit": ("scripts/edits/comments.py",),
    "readable-verilog-branch-simplify": (),
    "readable-verilog-pipeline": (),
    "readable-verilog-classify": (),
    "readable-verilog-compact": (),
    "readable-verilog-compare-optimize": (),
    "readable-verilog-fsm": (),
    "readable-verilog-always": (),
    "readable-verilog-generate-block": (),
    "readable-verilog-function": (),
    "readable-verilog-task": (),
    "readable-verilog-format": ("scripts/formatting/render.py", "scripts/formatting/regions.py"),
    "readable-verilog-review": ("scripts/checks/design.py", "scripts/checks/structure.py", "scripts/checks/procedural_paths.py", "scripts/checks/comments.py"),
    "readable-verilog-verify": ("scripts/verification/simulate.py",),
    "readable-verilog-debug": ("scripts/debugging/locate.py", "references/faults.md"),
    "readable-verilog-workspace": ("scripts/workspaces/layout.py",),
    "readable-verilog-fpga": ("references/device-families.md", "references/clock-io.md",
                              "references/logic-memory-dsp.md", "references/hard-ip.md"),
    "readable-verilog-bus": ("scripts/interfaces/catalog.py", "scripts/interfaces/ports.py", "references/profiles/serial/uart-8n1.json",
                             "references/profiles/serial/uart-8n1.svg",
                             "references/profiles/video/video-pipeline.json",
                             "references/profiles/video/video-pipeline.svg",
                             "references/profiles/video/bt656-trs.json",
                             "references/profiles/video/bt656-trs.svg",
                             "references/profiles/sampling/adc-coding.json",
                             "references/profiles/sampling/adc-coding.svg",
                             *(f"references/profiles/{family}.md" for family in BUS_FAMILIES)),
    "readable-verilog-manual": ("scripts/manuals/delivery.py", "scripts/manuals/export_documents.ps1",
                               "scripts/manuals/export_documents.sh", "scripts/manuals/writer_layout.py",
                               "references/source-manual.md"),
}


def check_document_export(skill):
    """验证文档转换依赖，不启动桌面 Office 或改动用户文件。"""
    linux = sys.platform.startswith("linux")
    shell = shutil.which("bash" if linux else "pwsh")
    if not shell:
        return {"status": "unavailable", "detail": "Bash was not found." if linux else "PowerShell 7 (pwsh) was not found."}
    scripts = skill / "scripts/manuals"
    command = ([shell, str(scripts / "export_documents.sh"), "--check-dependencies"] if linux else
               [shell, "-NoProfile", "-NonInteractive", "-File", str(scripts / "export_documents.ps1"), "-CheckDependencies"])
    try:
        probe = subprocess.run(command,
                               capture_output=True, encoding="utf-8", errors="replace", timeout=30)
    except (OSError, subprocess.TimeoutExpired) as error:
        return {"status": "unavailable", "detail": str(error)}
    if probe.returncode:
        return {"status": "unavailable", "detail": probe.stderr.strip() or probe.stdout.strip()}
    return {"status": "detected", "detail": probe.stdout.strip()}



def layout_issues(skill):
    issues = []
    recorded = (skill / INSTALL_RECORD).is_file()
    for name, paths in REQUIRED.items():
        directory = skill if name == TOTAL else skill.parent / name
        entry = directory / "SKILL.md"
        if not entry.is_file():
            issues.append(str(entry))
            continue
        expected = set(paths)
        if recorded:
            try:
                record = json.loads((directory / INSTALL_RECORD).read_bytes())
                files = record["files"]
                if not isinstance(files, dict):
                    raise ValueError("files must be a mapping")
                expected.update(files)
            except (OSError, KeyError, TypeError, ValueError) as error:
                issues.append(f"{directory / INSTALL_RECORD}: {error}")
        try:
            frontmatter = entry.read_text(encoding="utf-8").split("---", 2)
        except (OSError, UnicodeError) as error:
            frontmatter = []
            issues.append(f"{entry}: {error}")
        if len(frontmatter) != 3 or f"name: {name}" not in frontmatter[1].splitlines():
            issues.append(f"Skill name mismatch: {entry}")
        for path in sorted(expected):
            relative = Path(path)
            if relative.anchor or ".." in relative.parts:
                issues.append(f"Invalid relative path in {directory}: {path}")
            elif not (directory / relative).is_file():
                issues.append(str(directory / path))
    profiles = skill.parent / "readable-verilog-bus/references/profiles"
    for family in BUS_FAMILIES:
        index = profiles / (family + ".md")
        if index.is_file():
            for link in re.findall(r"\]\((" + family + r"/[\w.+-]+\.md)\)", index.read_text(encoding="utf-8")):
                if not (profiles / link).is_file():
                    issues.append(str(profiles / link))
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--env-dir", type=Path, help="override the suite's shared virtual environment")
    args = parser.parse_args()
    skill = Path(__file__).resolve().parents[1]
    checkout = skill.parent.parent
    source = skill.parent.name == "skills" and (checkout / "tools/setup_environment.py").is_file()
    override = args.env_dir or os.environ.get("READABLE_VERILOG_ENV")
    env = Path(override).absolute() if override else (checkout if source else skill) / ".venv"
    results = {}
    try:
        issues = layout_issues(skill)
        results["layout"] = {"passed": not issues, "missing_or_invalid": issues, "skills_checked": len(REQUIRED)}
    except (OSError, ValueError) as error:
        results["layout"] = {"passed": False, "error": str(error)}
    try:
        setup = runpy.run_path(str(skill / "scripts/setup_environment.py"))
        env = setup["environment_path"](skill, checkout if source else None, override)
        python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        pins = (skill / "requirements.txt").read_text().splitlines()
        probe = setup["probe_python"](python, env, skill, capture=True)
        results["python"] = {"passed": probe.returncode == 0, "interpreter": str(python), "requirements": pins}
        if probe.returncode:
            results["python"]["error"] = probe.stderr.strip()
    except (ImportError, OSError, ValueError, subprocess.TimeoutExpired) as error:
        results["python"] = {"passed": False, "error": str(error)}
    python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        tb = folder / "probe.v"
        tb.write_text('module probe; initial $display("ENV_PASS"); endmodule', encoding="ascii")
        try:
            run = subprocess.run([str(python), "-IB", "-m", "verilog_generator", "verify", str(tb),
                                  "--top", "probe", "--run", "--pass-marker", "ENV_PASS", "--fail-marker", "ENV_FAIL"],
                                 cwd=folder, capture_output=True, timeout=15)
            results["icarus"] = {"passed": run.returncode == 0}
            if run.returncode:
                results["icarus"]["error"] = (run.stderr or run.stdout).decode(errors="replace").strip()
        except (OSError, subprocess.TimeoutExpired) as error:
            results["icarus"] = {"passed": False, "error": str(error)}
        wave = folder / "probe.json"
        wave.write_text('{"signal":[{"name":"clk","wave":"p."}]}', encoding="ascii")
        try:
            renderer = shutil.which("wavedrom")
            if not renderer:
                raise FileNotFoundError("WaveDrom CLI is missing from PATH.")
            run = subprocess.run([renderer, "--input", wave.name], cwd=folder, capture_output=True, timeout=30)
            results["wavedrom"] = {"passed": run.returncode == 0 and run.stdout.lstrip().startswith(b"<svg")}
            if not results["wavedrom"]["passed"]:
                results["wavedrom"]["error"] = run.stderr.decode(errors="replace").strip() or "No SVG produced."
        except (OSError, subprocess.TimeoutExpired) as error:
            results["wavedrom"] = {"passed": False, "error": str(error)}
    document = check_document_export(skill.parent / "readable-verilog-manual")
    results["document_export"] = {"passed": document["status"] == "detected", **document}
    remedies = {
        "layout": "Restore the listed files from the matching release.",
        "python": "Run the suite's scripts/setup_environment.py for the reported environment.",
        "icarus": "Check the suite interpreter and its private Icarus installation (iverilog, vvp and ivl backend).",
        "wavedrom": "Restore the WaveDrom CLI and make wavedrom available on PATH.",
        "document_export": ("Check Bash, Python 3, Pandoc and LibreOffice Writer." if sys.platform.startswith("linux")
                            else "Check PowerShell 7 and the selected Word or LibreOffice backend."),
    }
    for key, item in results.items():
        if not item["passed"]:
            item["action"] = remedies[key]
    passed = all(item["passed"] for item in results.values())
    print(json.dumps({"passed": passed, "environment": str(env), "checks": results}, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.exit(main())


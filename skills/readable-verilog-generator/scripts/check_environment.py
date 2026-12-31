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
VENDOR_TASKS = ("spec-generator", "ip-configurator", "simulate-rtl", "rtl-elaboration-analysis",
                "timing-methodology-checks", "revision-control")
ADDITIONAL_VENDOR_TASKS = {
    "td": ("hw-ila-debug", "hw-ddrmc-debug", "hw-gt-debug", "hw-pcie-link-debug",),
    "gowin": ("ced-configurator", "hw-ila-debug", "hw-vio-debug", "hw-ddrmc-debug", "hw-gt-debug", "hw-pcie-link-debug",),
    "elinx": ("hw-ila-debug",),
    "efinity": ("ced-configurator", "hw-ila-debug", "hw-vio-debug", "hw-ddrmc-debug", "hw-gt-debug", "hw-pcie-link-debug",),
    "pds": ("ced-configurator", "ipi-assembler", "hw-ila-debug", "hw-vio-debug", "hw-ddrmc-debug", "hw-gt-debug", "hw-pcie-link-debug",),
    "fuxi": ("netlist-debug-insert", "hw-ila-debug",),
    "lattice": ("ced-configurator", "ipi-assembler", "rtl-lint", "hw-ila-debug", "hw-vio-debug", "hw-ddrmc-debug", "hw-gt-debug", "hw-pcie-link-debug",),
    "libero": ("ced-configurator", "ipi-assembler", "hw-ila-debug", "hw-vio-debug", "hw-ddrmc-debug", "hw-gt-debug", "hw-pcie-link-debug",),
}
ADDITIONAL_ENTRY_POINTS = {
    "hw-ila-debug": "scripts/check_capture_window.py",
    "hw-vio-debug": "scripts/check_probe_transaction.py",
    "hw-gt-debug": "scripts/check_prbs_window.py",
    "hw-ddrmc-debug": "scripts/check_training_report.py",
    "hw-pcie-link-debug": "scripts/check_link_trace.py",
    "ced-configurator": "scripts/check_reference_variant.py",
    "ipi-assembler": "scripts/check_system_connections.py",
    "rtl-lint": "scripts/check_lint_report.py",
    "netlist-debug-insert": "scripts/check_debug_binding.py",
}
NATIVE_WORKFLOW_FILES = {
    ("pds", "hw-ila-debug"): ("scripts/capture_session.tcl",),
    ("pds", "hw-vio-debug"): ("scripts/read_dvio.tcl",),
    ("pds", "hw-gt-debug"): ("scripts/hsst_scan.tcl",),
    ("pds", "hw-ddrmc-debug"): ("scripts/decode_hmic_training.py",),
    ("lattice", "ipi-assembler"): ("scripts/connect_interfaces.tcl",),
    ("libero", "ipi-assembler"): ("scripts/connect_design.tcl",),
    ("lattice", "rtl-lint"): ("scripts/run_lse_drc.py",),
    **{(vendor, "hw-ila-debug"): ("scripts/vcd_to_samples.py", "examples/edge_capture.vcd")
       for vendor in ("gowin", "efinity", "lattice", "libero")},
}
VENDOR_GROUPS = {
    f"readable-verilog-{vendor}-{task}": f"readable-verilog-{vendor}"
    for vendor, extra_tasks in ADDITIONAL_VENDOR_TASKS.items()
    for task in (*VENDOR_TASKS, *(("netlist-debug-insert",) if vendor not in ("elinx", "fuxi") else ()), *extra_tasks)
}
REQUIRED = {
    TOTAL: ("scripts/verilog_generator/__main__.py", "scripts/verilog_generator/resources/platforms.json",
            "scripts/setup_environment.py", "scripts/check_environment.py", "scripts/verilog_generator/dispatch.py", "scripts/verilog_generator/orchestration.py",
            "scripts/verilog_generator/existing_rtl.py",
            "references/host-goal.md", "requirements.txt"),
    "readable-verilog-spec": ("scripts/specs/specification.py", "scripts/specs/parameter_names.py", "scripts/specs/templates/module-spec.json"),
    "readable-verilog-model": ("scripts/models/golden.py",),
    "readable-verilog-schematic": ("scripts/schematic/extract.py", "scripts/schematic/monitor.py", "scripts/schematic/parameters.py",
                                   "scripts/schematic/edits.py", "scripts/schematic/revisions.py",
                                   "scripts/schematic/resets.py", "scripts/schematic/workspace_edit.py", "assets/web/editor.js", "scripts/schematic/server.py",
                                   "references/rtl-extraction.md", "references/interaction.md", "references/layout.md",
                                   "assets/web/index.html", "assets/web/diagram.js", "assets/web/app.js",
                                   "assets/web/workspace.css", "assets/web/vendor/elk.bundled.js", "assets/web/vendor/LICENSE.md"),
    "readable-verilog-precision": ("scripts/precision/search.py", "scripts/precision/replay.py", "references/usage.md"),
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
    "readable-verilog-format": ("scripts/formatting/render.py", "scripts/formatting/regions.py", "scripts/formatting/styles.py"),
    "readable-verilog-review": ("scripts/checks/design.py", "scripts/checks/structure.py", "scripts/checks/procedural_paths.py", "scripts/checks/comments.py"),
    "readable-verilog-verify": ("scripts/verification/simulate.py", "references/coverage-review.md"),
    "readable-verilog-debug": ("scripts/debugging/locate.py", "references/faults.md"),
    "readable-verilog-workspace": ("scripts/workspaces/layout.py",),
    **dict.fromkeys(VENDOR_GROUPS, ()),
    **{f"readable-verilog-{vendor}-{task}": ("examples/workflows.md", ADDITIONAL_ENTRY_POINTS[task],
                                             *NATIVE_WORKFLOW_FILES.get((vendor, task), ()))
       for vendor, tasks in ADDITIONAL_VENDOR_TASKS.items() for task in tasks},
    "readable-verilog-pds-spec-generator": (
        "scripts/check_spec.py",
        "examples/design_spec.json",
    ),
    "readable-verilog-pds-ip-configurator": (
        "scripts/check_idf.py",
        "scripts/create_fifo.py",
        "scripts/verify_fifo.py",
        "examples/rtl/fifo_capture.v",
        "examples/tb/tb_fifo_capture.v",
    ),
    "readable-verilog-pds-simulate-rtl": (
        "scripts/run_simulation.py",
        "examples/rtl/top.v",
        "examples/tb/tb_top.sv",
        "examples/tb/lut_tb.v",
    ),
    "readable-verilog-pds-rtl-elaboration-analysis": (
        "scripts/analyze_compile.py",
        "examples/compile/top.v",
        "examples/compile/compile.tcl",
    ),
    "readable-verilog-pds-timing-methodology-checks": (
        "scripts/check_timing.py",
        "examples/counter/top.v",
        "examples/counter/timing.tcl",
        "examples/counter/clocks.fdc",
    ),
    "readable-verilog-pds-netlist-debug-insert": (
        "scripts/check_fic.py",
        "scripts/create_fic.py",
    ),
    "readable-verilog-pds-revision-control": (
        "scripts/rebuild_project.py",
        "examples/rebuild/rtl/top.v",
        "examples/rebuild/constraints/top.fdc",
        "examples/rebuild/top.tcl",
    ),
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
    "readable-verilog-manual": ("scripts/manuals/delivery.py", "scripts/manuals/evidence.py", "scripts/manuals/metrics.py", "scripts/manuals/export_documents.ps1",
                               "scripts/manuals/export_documents.sh", "scripts/manuals/writer_layout.py",
                               "references/source-manual.md", "references/design-manual.md"),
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



def skill_directory(root, name):
    """Grouped source trees and flat platform installs contain the same individual skills."""
    group = VENDOR_GROUPS.get(name)
    if group and (root / group / "README.md").is_file():
        return root / group / name
    return root / name


def layout_issues(skill):
    issues = []
    recorded = (skill / INSTALL_RECORD).is_file()
    for name, paths in REQUIRED.items():
        directory = skill if name == TOTAL else skill_directory(skill.parent, name)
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


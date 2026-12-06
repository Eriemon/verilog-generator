"""Simulate the generated FIFO and synthesize its instrumentable PGL100H top."""
import argparse
import json
import shutil
import subprocess
from pathlib import Path
import xml.etree.ElementTree as ET


def run(command, cwd, log, marker=None):
    with log.open("wb") as stream:
        proc = subprocess.run(command, cwd=cwd, stdout=stream, stderr=subprocess.STDOUT, timeout=300)
    lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    failure = next((x for x in lines if x.lstrip().upper().startswith(("E:", "ERROR:", "FATAL:"))), None)
    if proc.returncode or failure or (marker and marker not in (line.strip() for line in lines)):
        raise ValueError(f"{log.name}: {failure or 'missing completion or exit ' + str(proc.returncode)}; {log}")


def verify(args):
    work = args.work.resolve()
    ip = work / "ip"
    descriptor = ET.parse(ip / "sample_fifo.idf").getroot()
    sources = [Path(f.attrib["pathname"]) for f in descriptor.findall("file_list/source/file")]
    if not sources or any(p.anchor or ".." in p.parts or not (ip / p).is_file() for p in sources):
        raise ValueError("invalid or missing synthesis inputs in the generated IDF")
    project = work / "prj/fifo_capture"
    project.mkdir(parents=True, exist_ok=False)
    examples = Path(__file__).resolve().parents[1] / "examples"
    for category in ("rtl", "tb"):
        shutil.copytree(examples / category, work / category)
    root = args.pds_root.resolve()
    library = root / "arch/vendor/pango/verilog/simulation"
    dut = work / "rtl/fifo_capture.v"
    tb = work / "tb/tb_fifo_capture.v"
    sim = work / "sim"
    sim.mkdir()
    inputs = [ip / p for p in sources] + [dut, tb]
    (sim / "sources.prj").write_text("".join('sv work "' + p.as_posix() + '"\n' for p in inputs),
                                     encoding="utf-8")
    xsim = args.xsim_bin.resolve()
    run([str(xsim / "xelab.bat"), "--prj", "sources.prj", "--timescale", "1ns/1ps",
         "--sourcelibdir", str(library), "--sourcelibext", ".v", "work.tb_fifo_capture", "-s", "fifo_sim"],
        sim, sim / "elaborate.txt")
    marker = "PASS FIFO: 512 writes, 512 ordered reads, overflow and underflow rejected"
    run([str(xsim / "xsim.bat"), "fifo_sim", "-runall"], sim, sim / "simulate.txt", marker)
    tcl = ["set_arch -family Logos -device PGL100H -package FBG900 -speedgrade -6"]
    tcl.extend("add_design {../../ip/" + p.as_posix() + "}" for p in sources)
    tcl.extend(["add_design {../../rtl/fifo_capture.v}", "compile -top_module fifo_capture",
                "synthesize -ads -selected_syn_tool_opt 2"])
    (project / "fifo_capture.tcl").write_text("\n".join(tcl) + "\n", encoding="utf-8")
    run([str(root / "bin/pds_shell.exe"), "-file", "fifo_capture.tcl"], project, project / "synthesis.log",
        'Process "Synthesize" done.')
    for name in ("fifo_capture.pds", "synthesize/fifo_capture_syn.vm", "synthesize/fifo_capture_syn.adf"):
        if not (project / name).is_file() or not (project / name).stat().st_size:
            raise ValueError(f"missing artifact: {name}")
    return {"status": "verified", "simulation": marker, "project": str(project / "fifo_capture.pds")}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--work", type=Path, required=True)
    cli.add_argument("--pds-root", type=Path, required=True)
    cli.add_argument("--xsim-bin", type=Path, required=True, help="directory containing xelab.bat and xsim.bat")
    try:
        result = verify(cli.parse_args())
    except (OSError, ET.ParseError, ValueError, subprocess.TimeoutExpired) as error:
        result = {"status": "blocked", "reason": str(error)}
    print(json.dumps(result))
    raise SystemExit(result["status"] != "verified")

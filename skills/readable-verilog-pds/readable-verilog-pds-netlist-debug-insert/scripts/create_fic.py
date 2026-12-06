"""Create a fresh debug configuration from scalar port bindings in a PDS synthesis netlist."""
import argparse
import json
from pathlib import Path
import re
import subprocess

from check_fic import check


def buffer_net(module, port, kind):
    """Resolve an external scalar to the fabric side of its actual I/O buffer."""
    external, fabric = ("I", "O") if kind == "GTP_INBUF" else ("O", "I")
    matches = []
    for cell in re.findall(r"\b" + kind + r"\s+([^;]+);", module):
        pins = dict(re.findall(r"\.(I|O)\s*\(\s*([A-Za-z_]\w*)\s*\)", cell))
        if pins.get(external) == port and fabric in pins:
            matches.append(pins[fabric])
    if len(matches) != 1:
        raise ValueError(f"{port}: expected one scalar {kind}, found {len(matches)}")
    return matches[0]


def create(args):
    project = args.project.resolve(strict=True)
    saved = project.read_text(encoding="utf-8-sig", errors="replace")
    part = {}
    for key in ("family", "device", "package", "speedgrade"):
        values = set(re.findall(r"\(_" + key + r"\s+([-\w]+)\)", saved))
        if len(values) != 1:
            raise ValueError(f"cannot identify unique project {key}")
        part[key] = values.pop()
    tops = set(re.findall(r'\(_option top_module\s+\(_string "([^"]+)"\)\)', saved))
    if len(tops) != 1:
        raise ValueError("cannot identify the synthesis top in this project")
    top = tops.pop()
    synth = project.parent / "synthesize"
    db = synth / (top + "_syn.adf")
    if not db.is_file() or not db.stat().st_size:
        raise ValueError(f"missing synthesis database: {db}")
    text = (synth / (top + "_syn.vm")).read_text(encoding="utf-8-sig", errors="replace")
    text = re.sub(r"/\*.*?\*/|//[^\n]*", "", text, flags=re.S)
    module = re.search(r"\bmodule\s+" + re.escape(top) + r"\b(.*?)\bendmodule\b", text, re.S)
    if not module:
        raise ValueError(f"top module {top} not found in synthesis netlist")
    clock = buffer_net(module[1], args.clock_port, "GTP_INBUF")
    nets = [buffer_net(module[1], name, "GTP_OUTBUF") for name in args.probe_port]
    if len(set(nets)) != len(nets):
        raise ValueError("duplicate or merged probe nets")
    # This workflow samples registered transaction flags in one clock domain.
    registers = [dict(re.findall(r"\.(CLK|Q)\s*\(\s*([A-Za-z_]\w*)\s*\)", cell))
                 for cell in re.findall(r"\bGTP_DFF\w*\s+([^;]+);", module[1])]
    for net in nets:
        if [r.get("CLK") for r in registers if r.get("Q") == net] != [clock]:
            raise ValueError(f"{net}: expected one register driven by {clock}")
    if args.depth not in (256, 512, 1024, 2048, 4096):
        raise ValueError("unsupported capture depth")
    fic = args.output.resolve()
    unit = "Project.unit<0>."
    lines = ["#Fabric Core Inserter Project File", "Project.device.designInputFile=" + db.as_posix(),
             "Project.device.ScanChain=1", "Project.device.UserJtag=0",
             "Project.device.deviceFamily=" + part["family"], "Project.device.deviceModel=" + part["device"],
             "Project.device.devicePackage=" + part["package"], "Project.device.deviceSpeedGrade=" + part["speedgrade"],
             "Project.Architecture=1 1 1", "Project.unit.dimension=1",
             unit + "clockChannel=" + clock, unit + "clockEdge=Rising", unit + "ramType=1",
             unit + f"dataDepth={args.depth}", unit + "dataEqualsTrigger=true",
             unit + "triggerSequencerLevels=1", unit + "triggerPortCount=1",
             unit + f"triggerPortWidth<0>={len(nets)}", unit + "triggerMatchCount<0>=1",
             unit + "triggerPortIsData<0>=true"]
    lines.extend(unit + f"triggerChannel<0><{bit}>={net}" for bit, net in enumerate(nets))
    with fic.open("x", encoding="utf-8") as output:
        output.write("\n".join(lines) + "\n")
    result = check(argparse.Namespace(fic=fic, unit=0, clock=clock, depth=args.depth,
                                      probe=[f"0.{i}={net}" for i, net in enumerate(nets)]))
    if result["status"] != "matched":
        raise ValueError(f"FIC readback failed: {result['issues']}")
    result.update(status="created", port_map=dict(zip([args.clock_port, *args.probe_port], [clock, *nets])),
                  part=part, fic=str(fic))
    return result


def insert(args, result):
    """Replay the owner's linear synthesis Tcl in a new sibling project and map the debug core."""
    base = args.project.resolve().parent
    source = args.build_tcl.resolve(strict=True)
    if source.parent != base:
        raise ValueError("build Tcl must be next to the synthesized project")
    recipe = source.read_text(encoding="utf-8-sig").splitlines()
    positions = [i for i, line in enumerate(recipe) if line.strip().startswith("compile -top_module ")]
    if len(positions) != 1 or not recipe[-1].strip().startswith("synthesize ") or any(
            line.strip().startswith("add_fic ") for line in recipe):
        raise ValueError("expected a linear compile/synthesis recipe without an existing FIC")
    variant = base.with_name(base.name + "_probed")
    variant.mkdir(exist_ok=False)
    # The example's relative RTL and IP locations resolve identically in this sibling directory.
    (variant / "capture.fic").write_bytes(args.output.read_bytes())
    recipe.insert(positions[0], "add_fic {capture.fic}")
    recipe.append("dev_map")
    entry = variant / "instrument.tcl"
    entry.write_text("\n".join(recipe) + "\n", encoding="utf-8")
    log = variant / "instrument.log"
    with log.open("wb") as output:
        proc = subprocess.run([str(args.pds_root.resolve() / "bin/pds_shell.exe"), "-file", entry.name],
                              cwd=variant, stdout=output, stderr=subprocess.STDOUT, timeout=900)
    lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    error = next((line for line in lines if line.lstrip().startswith(("E:", "ERROR:", "FATAL:"))), None)
    maps = [p for p in (variant / "device_map").glob("*_map.adf") if p.stat().st_size]
    if proc.returncode or error or "Core Insertion Complete." not in lines or 'Process "Device Map" done.' not in lines or len(maps) != 1:
        raise ValueError(f"insertion unverified: {error or 'missing map or native completion'}; see {log}")
    result.update(status="inserted", map=str(maps[0]), log=str(log))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--project", type=Path, required=True)
    cli.add_argument("--clock-port", required=True)
    cli.add_argument("--probe-port", action="append", required=True)
    cli.add_argument("--depth", type=int, default=1024)
    cli.add_argument("--output", type=Path, required=True)
    cli.add_argument("--build-tcl", type=Path, help="also insert using this project's synthesis recipe")
    cli.add_argument("--pds-root", type=Path)
    try:
        args = cli.parse_args()
        if args.build_tcl and not args.pds_root:
            raise ValueError("--build-tcl requires --pds-root")
        result = create(args)
        if args.build_tcl:
            insert(args, result)
    except (ValueError, OSError, subprocess.TimeoutExpired) as error:
        result = {"status": "blocked", "reason": str(error)}
    print(json.dumps(result))
    raise SystemExit(result["status"] not in ("created", "inserted"))

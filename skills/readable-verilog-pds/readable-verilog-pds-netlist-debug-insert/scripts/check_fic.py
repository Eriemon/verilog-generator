"""Read back one debug unit and compare its clock, capture depth and probe bit map."""
import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path


def check(args):
    prefix = f"Project.unit<{args.unit}>."
    fields = {}
    for line in args.fic.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        key, sep, value = line.partition("=")
        if sep and key.startswith(prefix):
            field = key[len(prefix):]
            if field in fields:
                raise ValueError(f"duplicate field {field}")
            fields[field] = value.strip()
    depth = int(fields.get("dataDepth", "0"))
    clock = fields.get("clockChannel")
    if not clock or depth <= 0:
        raise ValueError("missing unit, clock or capture depth")
    shared = fields.get("dataEqualsTrigger", "").lower()
    kind = {"true": "triggerChannel", "false": "dataChannel"}.get(shared)
    if not kind:
        raise ValueError("unknown capture channel format")
    pins = {}
    for field, value in fields.items():
        index = re.fullmatch(kind + r"<(\d+)><(\d+)>", field)
        if index and value:
            pins[f"{index[1]}.{index[2]}"] = value
    if not pins:
        raise ValueError("no supported capture bit map; inspect Inserter readback")
    problems = []
    if args.depth is not None and args.depth != depth:
        problems.append(f"depth mismatch: expected {args.depth}, actual {depth}")
    if args.clock is not None and args.clock != clock:
        problems.append(f"clock mismatch: expected {args.clock}, actual {clock}")
    for setting in args.probe:
        bit, sep, name = setting.partition("=")
        if not sep or not name or pins.get(bit) != name:
            problems.append(f"probe mismatch: expected {setting}, actual {pins.get(bit)}")
    compared = args.clock is not None or args.depth is not None or bool(args.probe)
    status = "mismatch" if problems else "matched" if compared else "inspected"
    return {"status": status, "unit": args.unit, "clock": clock, "depth": depth,
            "sample_bits": pins, "raw_sample_bits": len(pins) * depth, "issues": problems}


def run_map(args, result):
    project = args.build_project.resolve(strict=True)
    directory = project.parent
    saved = project.read_text(encoding="utf-8-sig", errors="replace")
    widget = re.search(r"\(_widget\s+wgt_my_fic_src\b(.*?)(?=\(_widget\b|\Z)", saved, re.S)
    registered = re.findall(r'\(_file\s+"([^"]+\.fic)"', widget[1], re.I) if widget else []
    if len(registered) != 1 or (directory / registered[0]).resolve() != args.fic.resolve():
        raise ValueError("cannot confirm the selected FIC as the single project insertion source")
    map_dir = directory / "device_map"
    before = {p: p.stat().st_mtime_ns for p in map_dir.glob("*_map.adf")}
    executable = shutil.which(args.shell)
    if executable is None:
        raise ValueError(f"PDS executable not found: {args.shell}; supply --shell")
    proc = subprocess.run([executable, "-project", project.name, "-run", "dev_map"], cwd=directory,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=args.timeout)
    text = proc.stdout.decode("utf-8", errors="replace")
    lines = [line.strip() for line in text.splitlines()]
    errors = [line for line in lines if re.match(r"^(?:E:|ERROR\b|FATAL\b)", line, re.I)]
    artifacts = [p.name for p in map_dir.glob("*_map.adf")
                 if p.stat().st_size and p.stat().st_mtime_ns != before.get(p)]
    inserted = "Core Insertion Complete." in lines
    mapped = 'Process "Device Map" done.' in lines
    success = proc.returncode == 0 and inserted and mapped and not errors and bool(artifacts)
    result.update(status="inserted" if success else "insertion_unverified", insertion_seen=inserted,
                  map_done=mapped, updated_map=artifacts, first_error=next(iter(errors), None))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fic", type=Path)
    parser.add_argument("--unit", type=int, default=0)
    parser.add_argument("--clock")
    parser.add_argument("--depth", type=int)
    parser.add_argument("--probe", action="append", default=[], metavar="PORT.BIT=NET")
    parser.add_argument("--build-project", type=Path, help="run device map on a project with this FIC registered")
    parser.add_argument("--shell", default="pds_shell")
    parser.add_argument("--timeout", type=int, default=1800)
    try:
        args = parser.parse_args()
        result = check(args)
        if args.build_project and not result["issues"]:
            run_map(args, result)
    except (ValueError, OSError, subprocess.TimeoutExpired) as error:
        result = {"status": "invalid_input", "reason": str(error)}
    print(json.dumps(result))
    raise SystemExit(result["status"] not in ("matched", "inspected", "inserted"))

"""Read the saved IP instance and compare its exact parameter keys to requested values."""
import argparse
import json
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path


def readback(args, wrapper):
    root = ET.parse(args.idf).getroot()
    instance = root.findtext("header/instance")
    if not instance or root.tag != "ip_inst":
        raise ValueError("unsupported IDF or missing instance")
    values = {}
    for node in root.findall("param_list/param"):
        key = node.findtext("name")
        if not key or key in values or node.find("value") is None:
            raise ValueError(f"missing or duplicate parameter: {key}")
        values[key] = node.findtext("value")
    mismatches = {}
    for assignment in args.expect:
        key, sep, wanted = assignment.partition("=")
        if not key or not sep:
            raise ValueError("expected KEY=VALUE")
        if values.get(key) != wanted:
            mismatches[key] = {"expected": wanted, "actual": values.get(key)}
    if wrapper and not mismatches:
        source = wrapper.read_text(encoding="utf-8-sig", errors="replace")
        source = re.sub(r"/\*.*?\*/|//[^\n]*", "", source, flags=re.S)
        if not re.search(r"\bmodule\s+" + re.escape(instance) + r"(?=[\s#(;])", source):
            mismatches["wrapper_module"] = instance
    if not values:
        raise ValueError("IDF contains no parameter entries")
    status = "inspected"
    if args.expect or wrapper:
        status = "mismatch" if mismatches else "matched"
    return {"status": status, "instance": instance, "parameters": values, "mismatches": mismatches}


def inspect(args):
    if not args.generate_with:
        return readback(args, args.wrapper)
    initial = readback(args, None)
    if initial["mismatches"]:
        return initial
    if not args.wrapper:
        raise ValueError("generation requires --wrapper")
    wrapper = args.wrapper.resolve()
    directory = args.idf.resolve().parent
    log = directory / "pds-ip-generate.log"
    if wrapper.parent != directory or wrapper.exists() or log.exists():
        raise ValueError("generate in a fresh IDF copy; wrapper and generation log must be new")
    executable = shutil.which(args.generate_with)
    if executable is None:
        raise ValueError(f"IP generator not found: {args.generate_with}")
    command = [executable, "-i", args.idf.name, "-log", log.name, "-disable-syn"]
    if args.model:
        command.extend(["-m", str(args.model.resolve())])
    proc = subprocess.run(command, cwd=directory, capture_output=True, timeout=args.timeout)
    report = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
    completed = re.search(r"(?m)^Done:\s*0 error\(s\),[^\n]*\s*\Z", report)
    console = (proc.stdout + b"\n" + proc.stderr).decode(errors="replace")
    errors = [line.strip() for line in (report + "\n" + console).splitlines()
              if re.match(r"^\s*(?:E:|ERROR\b|FATAL\b)", line, re.I)]
    if proc.returncode or not completed or errors:
        reason = errors[0] if errors else f"generator exit {proc.returncode}; zero-error footer: {bool(completed)}"
        return {"status": "generation_failed", "returncode": proc.returncode, "log": str(log), "first_error": reason}
    # Generation can rewrite the descriptor. Verify the persisted instance and wrapper.
    result = readback(args, args.wrapper)
    result["log"] = str(log)
    if result["instance"] != initial["instance"]:
        result["mismatches"]["instance"] = {"expected": initial["instance"], "actual": result["instance"]}
    result["status"] = "mismatch" if result["mismatches"] else "generated"
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("idf", type=Path)
    parser.add_argument("--expect", action="append", default=[], metavar="KEY=VALUE")
    parser.add_argument("--wrapper", type=Path)
    parser.add_argument("--generate-with", metavar="IP_GENERATE")
    parser.add_argument("--model", type=Path, help="IP model directory for native generation")
    parser.add_argument("--timeout", type=int, default=180)
    try:
        result = inspect(parser.parse_args())
    except (ET.ParseError, OSError, ValueError, subprocess.TimeoutExpired) as error:
        result = {"status": "invalid_input", "reason": str(error)}
    print(json.dumps(result))
    raise SystemExit(result["status"] not in ("matched", "inspected", "generated"))

"""Compile an explicit source list with Icarus and verify a testbench completion marker."""
import argparse
import json
import re
import shutil
from pathlib import Path
import subprocess
import tempfile


def simulate(args):
    if not args.pass_line.strip():
        raise ValueError("--pass-line cannot be empty")
    with tempfile.TemporaryDirectory() as temp:
        binary = str(Path(temp) / "sim.vvp")
        compile_cmd = ["iverilog", "-g2012", "-s", args.top, "-o", binary]
        for path in args.model_dir:
            compile_cmd.extend(["-y", path])
        for path in args.include:
            compile_cmd.extend(["-I", path])
        for stage, command in (("compile", compile_cmd + args.sources), ("simulate", ["vvp", binary])):
            if shutil.which(command[0]) is None:
                return {"status": "blocked", "stage": stage, "reason": f"executable not found: {command[0]}"}
            proc = subprocess.run(command, capture_output=True, text=True, errors="replace", timeout=args.timeout)
            output = proc.stdout + "\n" + proc.stderr
            lines = [line.strip() for line in output.splitlines()]
            if proc.returncode or any(re.match(r"^(?:\w+_FAIL|FAIL|ERROR|FATAL)(?=[:\s]|$)", line, re.I) for line in lines):
                return {"status": "failed", "stage": stage, "code": proc.returncode, "output": output}
        if args.pass_line not in lines:
            return {"status": "no_completion_marker", "stage": stage, "expected": args.pass_line, "output": output}
        return {"status": "passed", "top": args.top, "marker": args.pass_line}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--top", required=True)
    parser.add_argument("--pass-line", required=True)
    parser.add_argument("--model-dir", action="append", default=[])
    parser.add_argument("-I", dest="include", action="append", default=[])
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("sources", nargs="+")
    try:
        result = simulate(parser.parse_args())
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        result = {"status": "blocked", "reason": str(error)}
    print(json.dumps(result))
    raise SystemExit(result["status"] != "passed")

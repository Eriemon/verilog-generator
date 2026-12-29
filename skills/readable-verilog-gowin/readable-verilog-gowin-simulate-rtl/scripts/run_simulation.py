"""Compile the requested top and run its self-check using Icarus on PATH."""
import argparse
from pathlib import Path
import re
import subprocess
import sys
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--top", required=True)
    parser.add_argument("--pass-line", required=True, help="exact terminal line printed by the testbench")
    parser.add_argument("--timeout", type=int, default=60, help="seconds per stage")
    parser.add_argument("sources", nargs="+")
    args = parser.parse_args()
    if not args.pass_line.strip():
        parser.error("--pass-line cannot be empty")
    try:
        with tempfile.TemporaryDirectory() as work:
            executable = str(Path(work) / "bench.vvp")
            for stage, command in (
                ("compile", ["iverilog", "-g2012", "-s", args.top, "-o", executable, *args.sources]),
                ("simulate", ["vvp", executable]),
            ):
                run = subprocess.run(command, capture_output=True, text=True, errors="replace", timeout=args.timeout)
                print(run.stdout, end="")
                print(run.stderr, file=sys.stderr, end="")
                if run.returncode:
                    raise ValueError(f"{stage} exited with {run.returncode}")
                lines = (run.stdout + "\n" + run.stderr).splitlines()
                if any(re.match(r"^\s*(?:\w+_FAIL|FAIL|ERROR|FATAL)(?=[:\s]|$)", line, re.I) for line in lines):
                    raise ValueError(f"{stage} reported failure")
            if args.pass_line not in run.stdout.splitlines():
                raise ValueError("simulation ended without the expected terminal line")
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(f"> ERR: [Simulation] {error}", file=sys.stderr)
        return 1
    print("> INFO: [Simulation] Self-check completed")
    return 0


if __name__ == "__main__":
    sys.exit(main())

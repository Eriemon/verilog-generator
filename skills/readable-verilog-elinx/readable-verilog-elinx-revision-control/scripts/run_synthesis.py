"""Run the project's own synthesis Tcl from its working directory and retain the transcript."""
import argparse
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", type=Path, help="project synthesis Tcl, relative to the working directory")
    parser.add_argument("netlist", type=Path, help="expected new netlist declared by this Tcl")
    parser.add_argument("--log", type=Path, required=True, help="new transcript file")
    parser.add_argument("--tool", default="eLinx_synthesis", help="synthesis executable on PATH or its location")
    args = parser.parse_args()
    if not args.script.is_file() or args.netlist.exists():
        parser.error("use a valid synthesis Tcl and a clean build directory without the expected netlist")
    try:
        with args.log.open("xb") as transcript:
            run = subprocess.run([args.tool, "-Q", "-c", str(args.script.resolve())],
                                 stdout=transcript, stderr=subprocess.STDOUT)
        if run.returncode:
            raise ValueError(f"synthesis returned {run.returncode}; see {args.log}")
        if not args.netlist.is_file() or not args.netlist.stat().st_size:
            raise ValueError(f"missing or empty new netlist: {args.netlist}")
    except (OSError, ValueError) as error:
        print(f"> ERR: [eLinx] {error}", file=sys.stderr)
        return 1
    print(f"> INFO: [eLinx] New netlist: {args.netlist}; transcript: {args.log}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

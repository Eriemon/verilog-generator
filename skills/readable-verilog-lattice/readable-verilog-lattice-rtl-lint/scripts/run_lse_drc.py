"""Run LSE RTL DRC with the active project's synthesis argument file and keep a fresh log."""
import argparse
from pathlib import Path
import subprocess
import sys


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("project", type=Path, help="existing LSE .prj; launch from its normal synthesis working directory")
    cli.add_argument("--log", required=True, type=Path, help="new console log")
    cli.add_argument("--tool", default="synthesis", help="Radiant LSE executable")
    args = cli.parse_args()
    if not args.project.is_file() or args.project.suffix.lower() != ".prj":
        cli.error("supply the existing LSE synthesis .prj")
    try:
        with args.log.open("xb") as stream:
            result = subprocess.run([args.tool, "-f", str(args.project.resolve()), "-drc"],
                                    stdout=stream, stderr=subprocess.STDOUT)
        if result.returncode:
            raise ValueError(f"LSE returned {result.returncode}; inspect {args.log}")
    except (OSError, ValueError) as error:
        print(f"> ERR: [LSE DRC] {error}", file=sys.stderr)
        sys.exit(1)
    print(f"> INFO: [LSE DRC] Command finished; inspect the active rules and native findings in {args.log}")

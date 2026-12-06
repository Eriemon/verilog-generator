"""Index candidate HDL diagnostics in a text log and retain their original line numbers."""
import argparse
from pathlib import Path
import re


def diagnostics(lines):
    severity = re.compile(r"(?<!\w)(?:fatal|error|warning|warn)(?!\w)|错误|警告", re.IGNORECASE)
    summary = re.compile(r"^\s*(?:\d+\s+(?:error|warning)|(?:errors?|warnings?)\s*[:=]\s*\d+\s*$)", re.I)
    for number, line in enumerate(lines, 1):
        if severity.search(line) and not summary.search(line):
            yield number, line.rstrip()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--encoding", default="utf-8-sig")
    args = parser.parse_args()
    try:
        with args.log.open(encoding=args.encoding) as stream:
            rows = list(diagnostics(stream))
    except (OSError, UnicodeError, LookupError) as error:
        parser.exit(2, f"> ERR: [Log] {error}\n")
    for number, message in rows:
        print(f"{number}\t{message}")
    if not rows:
        parser.exit(1, "> WARNING: [Log] No candidate diagnostics found; inspect the raw transcript.\n")

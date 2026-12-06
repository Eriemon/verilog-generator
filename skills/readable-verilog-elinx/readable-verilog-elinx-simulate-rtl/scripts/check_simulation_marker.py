"""Read one completed simulator transcript with its actual process return code."""
import argparse
import json
import re
from pathlib import Path


def verdict(text, tag, returncode):
    marker = re.compile(r"^\[" + re.escape(tag) + r"\]\s+(PASS|FAIL)(?=[:\s]|$)")
    terminal = []
    first_error = None
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip().removeprefix("#").lstrip()
        if first_error is None and re.match(r"^(?:\*\*\s*)?(?:fatal|error)\s*:", line, re.I):
            first_error = {"line": number, "message": line}
        match = marker.match(line)
        if match:
            terminal.append({"line": number, "result": match[1], "message": line})
    if returncode or first_error or any(item["result"] == "FAIL" for item in terminal):
        status = "failed"
    elif len(terminal) == 1:
        status = "passed"
    else:
        status = "missing_marker" if not terminal else "ambiguous_run"
    return {"status": status, "tag": tag, "returncode": returncode, "terminal": terminal, "first_error": first_error}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--returncode", required=True, type=int)
    args = parser.parse_args()
    try:
        result = verdict(args.log.read_text(encoding="utf-8-sig", errors="replace"), args.tag, args.returncode)
    except OSError as error:
        parser.exit(1, f"> ERR: [Simulation] {error}\n")
    print(json.dumps(result))
    raise SystemExit(result["status"] != "passed")

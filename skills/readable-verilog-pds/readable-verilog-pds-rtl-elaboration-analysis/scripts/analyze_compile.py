"""Extract diagnostics with their line numbers and verify compile completion in a single-run log."""
import argparse
import json
import re
from pathlib import Path


def analyze(text):
    messages = []
    done = False
    for number, line in enumerate(text.splitlines(), 1):
        severity = re.match(r"^\s*(E:|ERROR\b|FATAL\b|W:|WARNING\b)", line, re.I)
        if severity:
            level = "warning" if severity[1].upper().startswith("W") else "error"
            messages.append({"line": number, "level": level, "message": line.strip()})
        if re.match(r'^\s*(?:Process "Compile" done\.|Executing\s*:\s*compile(?:\s+.*?)? successfully\.)\s*$', line):
            done = True
    errors = [msg for msg in messages if msg["level"] == "error"]
    status = "failed" if errors else "compiled" if done else "incomplete"
    return {"status": status, "completion_seen": done, "first_error": errors[0] if errors else None,
            "diagnostics": messages}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    try:
        data = parser.parse_args().log.read_bytes()
        encoding = "utf-16" if data.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
        result = analyze(data.decode(encoding, errors="replace"))
    except OSError as error:
        result = {"status": "invalid_input", "reason": str(error)}
    print(json.dumps(result))
    raise SystemExit(result["status"] != "compiled")

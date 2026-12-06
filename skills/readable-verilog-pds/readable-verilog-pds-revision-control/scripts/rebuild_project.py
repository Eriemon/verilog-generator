"""Replay an exported PDS Tcl script using listed inputs in a new directory."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess


def relative_path(name):
    path = Path(name)
    if path.anchor or ".." in path.parts or not path.parts:
        raise ValueError(f"expected a relative file path: {name}")
    return path


def rebuild(args):
    root = args.source.resolve(strict=True)
    work = args.work.resolve()
    script = relative_path(args.script)
    artifact = relative_path(args.artifact)
    inputs = {relative_path(name) for name in args.input} | {script}
    log_name = Path("pds-replay.log")
    if artifact in inputs or log_name in inputs or artifact == log_name:
        raise ValueError("inputs, log and expected artifact must be distinct")
    for rel in sorted(inputs):
        source = (root / rel).resolve()
        if not source.is_relative_to(root):
            raise ValueError(f"input outside source directory: {rel}")
        if not source.is_file():
            raise ValueError(f"missing input: {rel}")
    executable = shutil.which(args.shell)
    if executable is None:
        raise ValueError(f"PDS executable not found: {args.shell}; supply --shell")
    work.mkdir(parents=True, exist_ok=False)
    manifest = {}
    for rel in sorted(inputs):
        target = work / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / rel, target)
        manifest[rel.as_posix()] = hashlib.sha256(target.read_bytes()).hexdigest()
    log = work / log_name
    with log.open("wb") as stream:
        proc = subprocess.run([executable, "-file", str(script)], cwd=work, stdout=stream,
                              stderr=subprocess.STDOUT, timeout=args.timeout)
    text = log.read_text(encoding="utf-8", errors="replace")
    marker = f'Process "{args.action}" done.'
    errors = [s for s in text.splitlines() if re.match(r"^\s*(?:E:|ERROR\b|FATAL\b)", s, re.I)]
    output = work / artifact
    size = output.stat().st_size if output.is_file() else 0
    completed = marker in map(str.strip, text.splitlines())
    success = proc.returncode == 0 and completed and not errors and size > 0
    return {"status": "rebuilt" if success else "failed", "returncode": proc.returncode,
            "action": args.action, "completion_seen": completed,
            "first_error": next(iter(errors), None), "artifact": str(artifact), "bytes": size,
            "input_sha256": manifest, "log": str(log)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--script", required=True)
    parser.add_argument("--input", action="append", default=[])
    parser.add_argument("--action", required=True, help="native stage name, e.g. Compile or Synthesize")
    parser.add_argument("--artifact", required=True)
    parser.add_argument("--shell", default="pds_shell")
    parser.add_argument("--timeout", type=int, default=1800)
    try:
        result = rebuild(parser.parse_args())
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        result = {"status": "blocked", "reason": str(error)}
    print(json.dumps(result))
    raise SystemExit(result["status"] != "rebuilt")

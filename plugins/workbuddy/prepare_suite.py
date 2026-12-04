"""Prepare the shared runtime from visible, shallow WorkBuddy skill resources."""
import argparse
import hashlib
import json
import os
import posixpath
import re
import subprocess
import sys
from pathlib import Path
import tempfile


def flat_path(relative):
    path = Path(relative)
    if path.anchor or ".." in path.parts or len(path.parts) < 2:
        raise ValueError(f"Invalid suite path: {relative}")
    kind = "scripts" if path.suffix in {".py", ".ps1", ".v"} else "templates" if "templates" in path.parts else "references"
    return Path(kind, "--".join(path.parts))


def rebase_links(body, source, destination, targets):
    """Map relative Markdown links between two layouts. Leave external URLs and anchors alone."""
    def replace(match):
        link = match.group(1)
        if link.startswith("#") or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", link):
            return match.group()
        path, separator, fragment = link.partition("#")
        original = posixpath.normpath(posixpath.join(posixpath.dirname(source), path))
        if original not in targets:
            raise ValueError(f"Missing skill link in {source}: {link}")
        mapped = posixpath.relpath(targets[original], posixpath.dirname(destination) or ".")
        return "](" + mapped + separator + fragment + ")"
    return re.sub(r"\]\(([^()\s]+)\)", replace, body)


def prepare(skill, cache):
    index = (skill / "templates/suite-files.json").read_bytes()
    files = json.loads(index)
    key = hashlib.sha256(index).hexdigest()
    cache.mkdir(parents=True, exist_ok=True)
    destination = cache / key
    owner = destination / "readable-verilog-generator"
    if not destination.exists():
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            tree = Path(tmp) / "skills"
            originals = {flat_path(rel).as_posix(): rel for rel in files}
            for rel, expected in files.items():
                data = (skill / flat_path(rel)).read_bytes()
                if Path(rel).name == "SKILL.md":
                    data = rebase_links(data.decode("utf-8"), flat_path(rel).as_posix(), rel, originals).encode("utf-8")
                if hashlib.sha256(data).hexdigest() != expected:
                    raise ValueError(f"Damaged skill resource: {rel}")
                output = tree / rel
                output.parent.mkdir(parents=True, exist_ok=True)
                output.write_bytes(data)
            try:
                tree.rename(destination)
            except OSError:
                if not owner.is_dir():
                    raise
    if not (owner / "scripts/setup_environment.py").is_file():
        raise ValueError(f"Incomplete prepared suite: {destination}")
    return owner


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    default = Path(os.environ.get("LOCALAPPDATA") or os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    parser.add_argument("--cache-dir", type=Path, default=default / "readable-verilog/workbuddy-upload")
    parser.add_argument("--setup", action="store_true", help="check the private runtime and install missing tools")
    parser.add_argument("--offline-bundle", type=Path, help="path to the optional Windows companion ZIP")
    parser.add_argument("--blocked-markdown", type=Path, default=Path("output/verification-blocked.md"))
    args = parser.parse_args()
    skill = Path(__file__).resolve().parents[1]
    owner = prepare(skill, args.cache_dir.resolve())
    if args.setup:
        command = [sys.executable, "-B", str(owner / "scripts/setup_environment.py")]
        if subprocess.run([*command, "--check"], capture_output=True).returncode:
            filename = "workbuddy-offline-windows-x64-cp311.zip"
            companion = args.offline_bundle or next((base / filename for base in (Path.cwd(), skill, skill.parent)
                                                      if (base / filename).is_file()), None)
            if companion:
                command.extend(["--offline-bundle", str(companion)])
            command.extend(["--blocked-markdown", str(args.blocked_markdown.resolve())])
            subprocess.run(command, stdout=sys.stderr, check=True)
    print(owner)

"""Version each skill by its committed Markdown body changes."""
import argparse
import io
from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
# Git did not detect these moves as renames (the entry was also rewritten).
PRIOR_ENTRIES = {
    "readable-verilog-generator": ("SKILL.md",),
    "readable-verilog-rtl-implement": ("skills/readable-verilog-generate/SKILL.md",),
}
FRONT = re.compile(rb"\A(?:\xef\xbb\xbf)?---[ \t]*\r?\n(?P<fields>.*?)^---[ \t]*(?:\r?\n|\Z)", re.M | re.S)


def committed_files(root, revisions, paths):
    """Read the first available logical path per revision in a single Git batch."""
    objects = [(rev, path) for rev in sorted(revisions) for path in paths]
    request = "".join(f"{rev}:{path}\n" for rev, path in objects).encode()
    output = subprocess.check_output(["git", "cat-file", "--batch"], cwd=root, input=request)
    stream = io.BytesIO(output)
    contents = {}
    for rev, path in objects:
        header = stream.readline().rstrip(b"\n")
        if header.endswith(b" missing"):
            continue
        _, kind, size = header.split()
        if kind != b"blob":
            raise ValueError(f"Expected a file at {rev}:{path}")
        data = stream.read(int(size))
        if stream.read(1) != b"\n":
            raise ValueError("Incomplete git cat-file response")
        contents.setdefault(rev, data)
    return contents


def markdown_body(data):
    match = FRONT.match(data)
    body = data[match.end():] if match else data
    return body.replace(b"\r\n", b"\n")


def body_version(root, head, entry):
    paths = [entry.relative_to(root).as_posix(), *PRIOR_ENTRIES.get(entry.parent.name, ())]
    history = subprocess.check_output(
        ["git", "log", "--full-history", "--format=%H %P", head, "--", *paths], cwd=root
    ).decode("ascii").splitlines() if head else []
    commits = [line.split() for line in history]
    if not commits:
        return "v1.0.0"
    revisions = {rev for row in commits for rev in row}
    bodies = {rev: markdown_body(data) for rev, data in committed_files(root, revisions, paths).items()}
    changes = 0
    for revision, *parents in commits:
        if revision not in bodies:
            continue
        previous = [bodies[p] for p in parents if p in bodies]
        if previous and bodies[revision] not in previous:
            changes += 1
    hundreds, remainder = divmod(changes, 100)
    minor, patch = divmod(remainder, 10)
    return f"v{1 + hundreds}.{minor}.{patch}"


def with_version(data, version):
    """Edit only the version in the flat YAML metadata mapping used by these skills."""
    front = FRONT.match(data)
    if not front:
        raise ValueError("Missing SKILL.md YAML frontmatter")
    fields = front["fields"]
    newline = b"\r\n" if b"\r\n" in front[0] else b"\n"
    value = b'version: "' + version.encode("ascii") + b'"'
    key = re.search(rb"(?m)^metadata:[^\r\n]*", fields)
    if key is None:
        fields += b"metadata:" + newline + b"  " + value + newline
    else:
        if key[0].split(b"#", 1)[0].rstrip() != b"metadata:":
            raise ValueError("Expected metadata as an indented YAML mapping")
        start = key.end() + len(newline)
        following = fields[start:]
        other_field = re.search(rb"(?m)^[^\s#]", following)
        block = following[:other_field.start()] if other_field else following
        indent = re.search(rb"(?m)^([ ]+)\S", block)
        indent = indent[1] if indent else b"  "
        existing = re.search(rb"(?m)^" + indent + rb"version:[^\r\n]*", block)
        if existing:
            fields = fields[:start + existing.start()] + indent + value + fields[start + existing.end():]
        else:
            fields = fields[:start] + indent + value + newline + following
    return data[:front.start("fields")] + fields + data[front.end("fields"):]


def sync_versions(root, *, write=False):
    if subprocess.check_output(["git", "rev-parse", "--is-shallow-repository"], cwd=root).strip() != b"false":
        raise ValueError("A full Git checkout is required to count skill body changes.")
    ref = subprocess.run(["git", "rev-parse", "--verify", "--quiet", "HEAD"], cwd=root, capture_output=True)
    if ref.returncode not in (0, 1):
        raise ValueError(ref.stderr.decode(errors="replace"))
    head = ref.stdout.decode("ascii").strip()
    updates = {}
    versions = {}
    entries = list((root / "skills").glob("*/SKILL.md"))
    for group in ("td", "gowin", "elinx", "pds", "efinity", "lattice", "libero", "fuxi"):
        entries.extend((root / "skills" / f"readable-verilog-{group}").glob("*/SKILL.md"))
    for entry in sorted(entries):
        before = entry.read_bytes()
        version = body_version(root, head, entry)
        after = with_version(before, version)
        versions[entry.parent.name] = version
        if before != after:
            updates[entry] = (before, after)
    if not versions:
        raise ValueError("No skills/*/SKILL.md entries found.")
    if write:
        for entry, (before, after) in updates.items():
            if entry.read_bytes() != before:
                raise ValueError(f"File changed while calculating version: {entry}")
            entry.write_bytes(after)
    return versions, list(updates)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="report stale metadata (default)")
    mode.add_argument("--write", action="store_true", help="write versions from committed skill body changes")
    try:
        write = parser.parse_args().write
        versions, changed = sync_versions(ROOT, write=write)
        for name, version in versions.items():
            print(f"> INFO: [SkillVersion] {name} {version}")
        if changed and not write:
            print("> ERR: [SkillVersion] Stale entries: " + ", ".join(p.parent.name for p in changed), file=sys.stderr)
            sys.exit(1)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"> ERR: [SkillVersion] {error}")

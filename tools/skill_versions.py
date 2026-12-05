"""Version skill bodies using their Git history and the suite's major/minor line."""
import argparse
from collections import Counter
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


def release_line(data):
    match = re.fullmatch(rb"v?(\d+)\.(\d+)\.\d+", data.strip())
    if not match:
        raise ValueError(f"Invalid suite VERSION: {data!r}")
    # Independent skill versions start at 1.0.0, including in pre-1.0 checkouts.
    return max((1, 0), (int(match[1]), int(match[2])))


def body_version(root, head, entry, working_body, releases, working_line):
    paths = [entry.relative_to(root).as_posix(), *PRIOR_ENTRIES.get(entry.parent.name, ())]
    history = subprocess.check_output(
        ["git", "log", "--full-history", "--format=%H %P", head, "--", *paths], cwd=root
    ).decode("ascii").splitlines() if head else []
    commits = [line.split() for line in history]
    if not commits:
        return "1.0.0"
    revisions = {rev for row in commits for rev in row} | {head}
    bodies = {rev: markdown_body(data) for rev, data in committed_files(root, revisions, paths).items()}
    origins = []
    changes = Counter()
    for revision, *parents in commits:
        if revision not in bodies:
            continue
        previous = [bodies[p] for p in parents if p in bodies]
        line = releases.get(revision, (1, 0))
        if not previous:
            origins.append(line)
        elif all(bodies[revision] != body for body in previous):
            changes[line] += 1
    creation_line = min(origins, default=working_line)
    latest = max(changes, default=creation_line)
    # Preview only the first edit on a newer line. Its eventual commit is the
    # same .0 event; ordinary uncommitted edits never increment the patch.
    if head in bodies and working_body != bodies[head] and working_line > max(creation_line, latest):
        return f"{working_line[0]}.{working_line[1]}.0"
    if latest > creation_line:
        return f"{latest[0]}.{latest[1]}.{changes[latest] - 1}"
    return f"1.0.{sum(changes.values())}"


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
    revisions = subprocess.check_output(["git", "rev-list", head], cwd=root).decode("ascii").splitlines() if head else []
    releases = {rev: release_line(data) for rev, data in committed_files(root, revisions, ["VERSION"]).items()}
    version_file = root / "VERSION"
    working_line = release_line(version_file.read_bytes()) if version_file.is_file() else releases.get(head, (1, 0))
    updates = {}
    versions = {}
    for entry in sorted((root / "skills").glob("*/SKILL.md")):
        before = entry.read_bytes()
        version = body_version(root, head, entry, markdown_body(before), releases, working_line)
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
    mode.add_argument("--write", action="store_true", help="write versions for the current release line")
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

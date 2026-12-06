"""Compare declared project inputs and deterministic outputs across two build directories."""
import argparse
import hashlib
import json
from pathlib import Path


def digest(root, relative):
    path = (root / relative).resolve()
    if Path(relative).is_absolute() or not path.is_relative_to(root):
        raise ValueError(f"expected a project-relative file: {relative}")
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"missing or empty file: {path}")
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def compare(manifest, baseline, rebuilt):
    """A match requires distinct build trees, supplied inputs and independently generated outputs."""
    if baseline.is_relative_to(rebuilt) or rebuilt.is_relative_to(baseline):
        raise ValueError("use separate build directories")
    seen = set()
    rows = []
    for group in ("inputs", "outputs"):
        paths = manifest[group]
        if not isinstance(paths, list) or not paths:
            raise ValueError(f"empty or invalid {group} list")
        for item in paths:
            path = Path(item)
            if path in seen or ".." in path.parts or path.is_absolute():
                raise ValueError(f"duplicate or non-project path: {item}")
            seen.add(path)
            left, right = digest(baseline, path), digest(rebuilt, path)
            rows.append({"group": group, "path": item, "baseline": left, "rebuilt": right, "match": left == right})
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("rebuilt", type=Path)
    args = parser.parse_args()
    try:
        rows = compare(json.loads(args.manifest.read_bytes()), args.baseline.resolve(), args.rebuilt.resolve())
        passed = all(row["match"] for row in rows)
        result = {"files_match": passed, "files": rows}
    except (OSError, ValueError, TypeError, KeyError) as error:
        passed = False
        result = {"files_match": False, "error": str(error)}
    print(json.dumps(result))
    raise SystemExit(not passed)

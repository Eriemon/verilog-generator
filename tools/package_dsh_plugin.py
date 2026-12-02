"""Build the optional offline-installable DSH bundle from the same payload as the skill installer."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from install_suite import package


def build(root, destination):
    plugin = root / "plugins/deepseek-harness"
    manifest = json.loads((plugin / "package.json").read_bytes())
    version = (root / "VERSION").read_text().strip().removeprefix("v")
    if manifest["version"] != version:
        raise ValueError("Plugin version must match VERSION.")
    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
    if not npm:
        raise ValueError("npm is required to pack the DSH plugin.")
    destination.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination) as tmp:
        stage = Path(tmp) / "suite"
        package(root, stage)
        for name in ("package.json", "cordis.patch.yml", "index.js"):
            shutil.copy2(plugin / name, stage / name)
        source_hash = hashlib.sha256((stage / "RELEASE_RECEIPT.json").read_bytes())
        for name in ("package.json", "cordis.patch.yml", "index.js"):
            source_hash.update((stage / name).read_bytes())
        manifest["rvg_bundle_source_sha256"] = source_hash.hexdigest()
        (stage / "package.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        shutil.copy2(root / "docs/plugins/deepseek-harness/index.md", stage / "README.md")
        result = subprocess.run([npm, "pack", "--offline", "--ignore-scripts", "--json", "--pack-destination", tmp],
                                cwd=stage, capture_output=True, text=True, errors="replace")
        if result.returncode:
            raise ValueError(result.stderr.strip() or result.stdout.strip())
        filename = json.loads(result.stdout)[0]["filename"]
        if filename != f"{manifest['name']}-{version}.tgz":
            raise ValueError(f"Unexpected npm artifact: {filename}")
        output = destination / filename
        os.replace(Path(tmp) / filename, output)
    return output


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=root / "dist")
    try:
        print(f"> INFO: [DSH] {build(root, parser.parse_args().out_dir.resolve())}")
    except (OSError, ValueError) as error:
        print(f"> ERR: [DSH] {error}", file=sys.stderr)
        sys.exit(1)

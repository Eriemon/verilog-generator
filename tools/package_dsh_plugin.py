"""Build the optional offline-installable DSH bundle from the same payload as the skill installer."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urljoin, urlsplit

from install_suite import checks, package


def npm_readme(markdown, version):
    """Resolve repository-relative links in the plugin's npm landing page."""
    repo = f"https://github.com/Eriemon/verilog-generator/blob/v{version}/"
    raw = f"https://raw.githubusercontent.com/Eriemon/verilog-generator/v{version}/"

    def link(match):
        prefix, target = match.groups()
        if urlsplit(target).scheme or target.startswith(("#", "/")):
            return match[0]
        image = prefix.startswith(("![", "src="))
        return prefix + urljoin(raw if image else repo, target)

    # The project README uses triple-backtick fences and ordinary inline links.
    parts = re.split(r"(?ms)(^```[^\n]*\n.*?^```[ \t]*$)", markdown)
    for index in range(0, len(parts), 2):
        parts[index] = re.sub(r'(!?\[[^\]\n]*\]\(|\b(?:href|src)=")([^\s")]+)', link, parts[index])
    return "".join(parts)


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
        # DSH discovers immediate children. Keep each vendor skill and its resources together.
        skills = stage / "skills"
        for member, group in checks["VENDOR_GROUPS"].items():
            (skills / group / member).rename(skills / member)
        for group in set(checks["VENDOR_GROUPS"].values()):
            (skills / group / "README.md").unlink()
            (skills / group).rmdir()
        for name in ("package.json", "cordis.patch.yml", "index.js"):
            shutil.copy2(plugin / name, stage / name)
        readme = stage / "README.md"
        page = (plugin / "README.md").read_text(encoding="utf-8")
        readme.write_bytes(npm_readme(page, version).encode("utf-8"))
        source_hash = hashlib.sha256((stage / "RELEASE_RECEIPT.json").read_bytes())
        for name in ("package.json", "cordis.patch.yml", "index.js", "README.md"):
            source_hash.update((stage / name).read_bytes())
        manifest["rvg_bundle_source_sha256"] = source_hash.hexdigest()
        (stage / "package.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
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

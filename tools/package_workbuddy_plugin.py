"""Build the WorkBuddy Open Platform upload and the separate local marketplace."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

from runpy import run_path

from install_suite import MEMBERS, TOTAL, WINDOWS_ICARUS, WINDOWS_WHEELS, package


def upload_entry(stage, source, version, targets, rebase_links):
    """Use the same orchestration text in the root entry and the cached suite."""
    rel = TOTAL + "/SKILL.md"
    canonical = (stage / "skills" / rel).read_text(encoding="utf-8").split("---", 2)[2].strip()
    title, rest = canonical.split("\n", 1)
    metadata, setup = (source / "upload-skill.md").read_text(encoding="utf-8").split("---", 2)[1:]
    body = rebase_links(rest, rel, "SKILL.md", targets)
    return "---" + metadata.replace("__VERSION__", version) + "---\n\n" + title + "\n\n" + setup.strip() + "\n" + body + "\n"


def build(root, destination):
    version = (root / "VERSION").read_text().strip().removeprefix("v")
    destination.mkdir(parents=True, exist_ok=True)
    output = destination / f"workbuddy-readable-verilog-{version}.zip"
    market_output = destination / f"workbuddy-marketplace-{version}.zip"
    with tempfile.TemporaryDirectory(dir=destination) as tmp:
        stage = Path(tmp) / "suite"
        package(root, stage)
        market = Path(".codebuddy-plugin/marketplace.json")
        manifest = Path("skills/.codebuddy-plugin/plugin.json")
        if (root / market).exists() or (root / manifest).exists():
            listing = json.loads((root / market).read_bytes())
            metadata = json.loads((root / manifest).read_bytes())
        else:
            metadata = {"name": "readable-verilog", "version": version, "skills": "./",
                        "description": "RTL design, simulation, debugging and documentation skills",
                        "author": {"name": "Eriemon"}, "license": "Apache-2.0"}
            listing = {"name": "readable-verilog-tools", "owner": metadata["author"],
                       "plugins": [{"name": metadata["name"], "source": "./skills", "version": version,
                                    "description": metadata["description"]}]}
        entry, = listing["plugins"]
        if entry["name"] != metadata["name"] or metadata["version"] != version or entry["version"] != version:
            raise ValueError("WorkBuddy plugin and marketplace must match the suite version")
        archive = Path(tmp) / market_output.name
        with ZipFile(archive, "w", ZIP_DEFLATED) as bundle:
            bundle.writestr(market.as_posix(), json.dumps(listing, ensure_ascii=False, indent=2))
            bundle.writestr(manifest.as_posix(), json.dumps(metadata, ensure_ascii=False, indent=2))
            for path in sorted((stage / "skills").rglob("*")):
                if path.is_file():
                    bundle.write(path, path.relative_to(stage).as_posix())
            bundle.write(stage / "LICENSE", "skills/LICENSE")
            bundle.write(stage / "docs/plugins/workbuddy.md", "README.md")
        source = root / "plugins/workbuddy"
        upload = Path(tmp) / output.name
        helpers = run_path(str(source / "prepare_suite.py"))
        skills = stage / "skills"
        targets = {}
        for name in MEMBERS:
            for path in sorted((skills / name).rglob("*")):
                if path.is_file():
                    rel = path.relative_to(skills).as_posix()
                    targets[rel] = helpers["flat_path"](rel).as_posix()
        if len({flat.casefold() for flat in targets.values()}) != len(targets):
            raise ValueError("Duplicate shallow upload path")
        originals = {flat: rel for rel, flat in targets.items()}
        index = {}
        with ZipFile(upload, "w", ZIP_DEFLATED) as bundle:
            bundle.writestr("SKILL.md", upload_entry(stage, source, version, targets, helpers["rebase_links"]))
            bundle.write(source / "prepare_suite.py", "scripts/prepare_suite.py")
            bundle.write(stage / "LICENSE", "references/LICENSE.txt")
            for rel, flat in targets.items():
                data = (skills / rel).read_bytes()
                index[rel] = hashlib.sha256(data).hexdigest()
                if Path(rel).name == "SKILL.md":
                    text = data.decode("utf-8")
                    visible = helpers["rebase_links"](text, rel, flat, targets)
                    if helpers["rebase_links"](visible, flat, rel, originals) != text:
                        raise ValueError(f"Skill links do not round-trip: {rel}")
                    data = visible.encode("utf-8")
                bundle.writestr(flat, data)
            bundle.writestr("templates/suite-files.json", json.dumps(index, sort_keys=True))
        with ZipFile(upload) as packed:
            paths = packed.namelist()
            if any(name != "SKILL.md" and (name.count("/") != 1 or name.split("/")[0] not in
                   {"scripts", "references", "templates"}) for name in paths):
                raise ValueError("Upload resources must be direct children of scripts, references or templates")
            header = packed.read("SKILL.md").decode("utf-8").split("---", 2)
            if len(header) != 3 or header[0]:
                raise ValueError("Upload SKILL.md must start with YAML frontmatter")
            fields = dict(line.split(": ", 1) for line in header[1].splitlines() if ": " in line and not line.startswith(" "))
            for key in ("name", "display_name", "display_name_en", "description", "description_zh", "description_en", "version", "author"):
                if not fields.get(key, "").strip().strip('"'):
                    raise ValueError(f"Upload SKILL.md missing frontmatter field: {key}")
            if fields["version"].strip('"') != version:
                raise ValueError("Upload SKILL.md version mismatch")
        if upload.stat().st_size > 3_000_000 or archive.stat().st_size > 3_000_000:
            raise ValueError("WorkBuddy ZIP exceeds the 3 MB size budget")
        os.replace(archive, market_output)
        companion = Path(tmp) / "workbuddy-offline-windows-x64-cp311.zip"
        with ZipFile(companion, "w", ZIP_DEFLATED) as bundle:
            for path in sorted((stage / WINDOWS_ICARUS).iterdir()):
                bundle.write(path, path.name)
            for wheel in sorted((stage / WINDOWS_WHEELS).glob("*.whl")):
                bundle.write(wheel, "wheelhouse/" + wheel.name)
        os.replace(companion, destination / companion.name)
        os.replace(upload, output)
    return output


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=root / "dist")
    args = parser.parse_args()
    print(f"> INFO: [WorkBuddy] {build(root, args.out_dir.resolve())}")

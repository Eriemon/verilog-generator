"""Locate one declared source within a named Radiant implementation."""
import argparse
import json
from pathlib import Path
from xml.etree import ElementTree


def source_set(path, implementation):
    root = ElementTree.parse(path).getroot()
    if root.tag != "RadiantProject":
        raise ValueError("expected a Radiant RDF")
    matches = [node for node in root.findall("Implementation") if node.get("title") == implementation]
    if len(matches) != 1:
        raise ValueError(f"expected one implementation named {implementation}, found {len(matches)}")
    impl = matches[0]
    return [{"name": node.attrib["name"], "type": node.attrib["type"]} for node in impl.findall("Source")]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rdf", type=Path)
    parser.add_argument("--impl", required=True)
    parser.add_argument("--source", required=True, help="exact Source name in the RDF")
    args = parser.parse_args()
    try:
        sources = source_set(args.rdf, args.impl)
        selected = [row for row in sources if row["name"] == args.source]
        present = (args.rdf.parent / args.source.replace("\\", "/")).is_file()
    except (OSError, KeyError, ValueError, ElementTree.ParseError) as error:
        parser.exit(1, f"> ERR: [Radiant] {error}\n")
    print(json.dumps({"implementation": args.impl, "declarations": selected, "file_exists": present}))
    raise SystemExit(len(selected) != 1 or not present)

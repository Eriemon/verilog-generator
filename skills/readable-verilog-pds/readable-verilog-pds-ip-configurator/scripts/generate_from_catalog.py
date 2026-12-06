"""Create a Verilog instance from a PDS XML IP model and verify native generation."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET

from check_idf import inspect


def catalog(model):
    # The generator action section after param_list is vendor syntax, not generic XML.
    text, end, _ = (model / "index.xml").read_text(encoding="utf-8-sig").partition("</param_list>")
    if not end:
        raise ValueError("model has no XML parameter catalog")
    root = ET.fromstring(text + end + "</ip_index>")
    if root.tag != "ip_index":
        raise ValueError("unsupported model descriptor")
    fields = {}
    for node in root.findall("param_list/param"):
        key = node.findtext("name")
        if not key or key in fields or node.find("default") is None:
            raise ValueError(f"missing key/default or duplicate parameter: {key}")
        fields[key] = node
    if not fields:
        raise ValueError("empty parameter catalog")
    return root, fields


def describe(model):
    root, fields = catalog(model)
    return {"status": "catalog", "model": root.findtext("header/name"),
            "families": [node.get("name") for node in root.findall("supported/family")],
            "parameters": {key: {"default": field.findtext("default"), "type": field.findtext("type"),
                                 "min": field.findtext("min"), "max": field.findtext("max"),
                                 "choices": [item.text for item in field.findall("item")]}
                           for key, field in fields.items()}}


def generate(model, output, generator, target, instance, changes, *, expected_model=None):
    root, fields = catalog(model)
    if expected_model is not None and root.findtext("header/name") != expected_model:
        raise ValueError(f"expected model: {expected_model}")
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", instance):
        raise ValueError("expected a Verilog module identifier")
    families = [f for f in root.findall("supported/family") if f.get("name") == target["family"]]
    if len(families) != 1:
        raise ValueError("selected family is absent or ambiguous in this catalog")
    devices = [d.get("name", "") for d in families[0].findall("device")]
    allowed = {d for d in devices if d and not d.startswith("!") and d != "*"}
    if "!" + target["device"] in devices or (allowed and "*" not in devices and target["device"] not in allowed):
        raise ValueError("device is outside the model's declared device list")
    if changes.keys() - fields.keys():
        raise ValueError(f"unknown parameters: {sorted(changes.keys() - fields.keys())}")
    descriptor = ET.Element("ip_inst")
    header = ET.SubElement(descriptor, "header")
    for key in ("vendor", "name", "version"):
        value = root.findtext("header/" + key)
        if not value:
            raise ValueError(f"missing model identity: {key}")
        ET.SubElement(header, key).text = value
    for key, value in {"instance": instance, **target}.items():
        ET.SubElement(header, key).text = value
    params = ET.SubElement(descriptor, "param_list")
    for key, field in fields.items():
        value = changes.get(key, field.findtext("default"))
        if key in changes:
            choices = [item.text for item in field.findall("item") if item.text is not None]
            if choices and value not in choices:
                raise ValueError(f"{key} must be one of {choices}")
            if field.findtext("type") == "int":
                number = int(value)
                for bound in ("min", "max"):
                    limit = field.findtext(bound, "")
                    if re.fullmatch(r"-?\d+", limit):
                        if (bound == "min" and number < int(limit)) or (bound == "max" and number > int(limit)):
                            raise ValueError(f"{key} violates {bound}={limit}")
        param = ET.SubElement(params, "param")
        ET.SubElement(param, "name").text = key
        ET.SubElement(param, "value").text = value
    executable = shutil.which(str(generator))
    if not executable:
        raise ValueError(f"cannot locate IP generator: {generator}")
    output.mkdir(parents=True, exist_ok=False)
    idf = output / (instance + ".idf")
    ET.indent(descriptor)
    ET.ElementTree(descriptor).write(idf, encoding="utf-8", xml_declaration=True)
    result = inspect(argparse.Namespace(idf=idf, expect=[f"{k}={v}" for k, v in changes.items()],
                     wrapper=output / (instance + ".v"), generate_with=str(Path(executable).resolve()),
                     model=model, timeout=180))
    if result["status"] == "generated":
        saved = ET.parse(idf).getroot()
        wrong_target = [k for k, v in target.items() if saved.findtext("header/" + k) != v]
        files = [n.get("pathname") for n in saved.findall("file_list/source/file")]
        missing = [f for f in files if not f or not (output / f).is_file()]
        result.update(target_mismatches=wrong_target, synthesis_sources=files, missing_sources=missing)
        if wrong_target or not files or missing:
            result["status"] = "incomplete_generation"
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--describe", action="store_true", help="list catalog identity and parameter metadata only")
    parser.add_argument("--output", type=Path, help="new instance directory")
    parser.add_argument("--generator", default="ip_generate")
    for key in ("family", "device", "package", "speedgrade", "instance"):
        parser.add_argument("--" + key)
    parser.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    args = parser.parse_args()
    try:
        changes = {}
        for entry in args.set:
            key, sep, value = entry.partition("=")
            if not sep or not key or key in changes:
                raise ValueError(f"expected a unique KEY=VALUE: {entry}")
            changes[key] = value
        target = {k: getattr(args, k) for k in ("family", "device", "package", "speedgrade")}
        if args.describe:
            if any(target.values()) or args.instance or args.output or changes:
                parser.error("--describe only needs --model")
            result = describe(args.model)
        else:
            if not all(target.values()) or not args.instance or not args.output:
                parser.error("generation needs --family, --device, --package, --speedgrade, --instance and --output")
            result = generate(args.model.resolve(), args.output.resolve(), args.generator, target, args.instance, changes)
    except (ValueError, OSError, ET.ParseError, subprocess.TimeoutExpired) as error:
        result = {"status": "blocked", "reason": str(error)}
    print(json.dumps(result))
    raise SystemExit(result["status"] not in ("catalog", "generated"))

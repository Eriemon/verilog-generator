"""Resolve a specified FPGA target to a family guide and its resource rows."""
import json
from pathlib import Path
import re


def lookup(vendor="", family="", part="", resource="", *, detail=True):
    module = Path(__file__).resolve()
    skill = module.parents[2]
    refs = skill / "references" if (skill / "SKILL.md").is_file() else module.with_name("references")
    catalog = json.loads((refs / "catalog.json").read_bytes())
    names = catalog["vendors"]

    def key(value):
        return re.sub(r"[\s_-]+", "", value.casefold())

    resource_key = next((k for k, aliases in catalog["resources"].items()
                         if key(resource) in map(key, [k, *aliases])), None)
    if resource and not resource_key:
        return {"passed": False, "status": "unknown_resource", "available": list(catalog["resources"])}
    vendors = [v for v, row in names.items() if not vendor or key(vendor) in map(key, [v, *row["aliases"]])]
    if not vendors:
        return {"passed": False, "status": "unknown_vendor", "available": list(names)}
    if not family and not part:
        if not vendor:
            return {"passed": True, "status": "select_vendor", "available": vendors}
        return {"passed": True, "status": "select_family", "vendor": vendors[0],
                "reference": str(refs / vendors[0] / "README.md"),
                "available": list(names[vendors[0]]["families"])}
    matches = []
    for v in vendors:
        for label, row in names[v]["families"].items():
            if family and key(family) not in map(key, [label, *row.get("aliases", [])]):
                continue
            if part and not re.match(row["part"], part.strip(), re.IGNORECASE | re.ASCII):
                continue
            matches.append((v, label, row))
    if len(matches) != 1:
        return {"passed": False, "status": "ambiguous_target" if matches else "unmatched_target",
                "requested": {"vendor": vendor, "family": family, "part": part},
                "available": [f"{v}/{f}" for v, f, _ in matches] or
                             [f"{v}/{f}" for v in vendors for f in names[v]["families"]]}
    v, label, row = matches[0]
    directory = refs / v / row["directory"]
    path = directory / "README.md"
    result = {"passed": True, "status": "family_reference", "vendor": v, "family": label,
              "part": part, "reference": str(path)}
    if detail:
        table, sources = path.read_text(encoding="utf-8").split("### 依据", 1)
        rows = dict(re.findall(r"^\| ([^|]+?) \| ([^|]+?) \|$", table, re.MULTILINE))
        available = {k: rows[folder] for k in catalog["resources"]
                     if (folder := "bram" if k == "ram" else k) in rows}
        if resource_key and resource_key not in available:
            return {**result, "passed": False, "status": "resource_not_catalogued",
                    "resource": resource_key, "available": list(available)}
        result["resources"] = {resource_key: available[resource_key]} if resource_key else available
        result["sources"] = sources.strip().splitlines()
        if resource_key:
            # The family row links only to the manuals applicable to this resource.
            guides = re.findall(r"\]\(([a-z]+/[\w-]+\.md)\)", result["resources"][resource_key])
            result["guides"] = []
            for relative in guides:
                manual = (directory / relative).resolve()
                result["guides"].append({"path": str(manual), "scope": v,
                                         "markdown": manual.read_text(encoding="utf-8")})
    return result

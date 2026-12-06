"""Check the declared ports, clock data and unresolved decisions of a PDS design."""
import argparse
import json
import math
from pathlib import Path


def validate(spec):
    if not isinstance(spec, dict):
        raise ValueError("specification must be a JSON object")
    issues = []
    for field in ("name", "target_device"):
        if not isinstance(spec.get(field), str) or not spec[field].strip():
            issues.append(f"missing {field}")
    blocks = spec.get("blocks")
    if not isinstance(blocks, list) or not blocks:
        raise ValueError("blocks must be a nonempty list")
    block_names = set()
    interfaces = {}
    for block in blocks:
        if not isinstance(block, dict):
            raise ValueError("invalid block")
        name = block.get("name")
        if not isinstance(name, str) or not name.strip() or name in block_names:
            issues.append(f"invalid or duplicate block: {name}")
        else:
            block_names.add(name)
        if not isinstance(block.get("description"), str) or not block["description"].strip():
            issues.append(f"{name}: observable behavior is missing")
        ports = block.get("interfaces")
        if not isinstance(ports, list) or not ports:
            raise ValueError(f"{name}: interfaces must be a nonempty list")
        names = set()
        for port in ports:
            if not isinstance(port, dict):
                raise ValueError(f"{name}: invalid interface")
            pin = port.get("name")
            if not isinstance(pin, str) or not pin.strip() or pin in names:
                issues.append(f"{name}: invalid or duplicate port {pin}")
            else:
                names.add(pin)
                interfaces[f"{name}.{pin}"] = port
            if port.get("direction") not in ("in", "out", "bidirectional"):
                issues.append(f"{name}.{pin}: invalid direction")
            width = port.get("width_bits")
            if type(width) is not int or width < 1:
                issues.append(f"{name}.{pin}: invalid width")
            if port.get("protocol") == "clock":
                mhz = port.get("clock_mhz")
                if width != 1 or type(mhz) not in (float, int) or not math.isfinite(mhz) or mhz <= 0:
                    issues.append(f"{name}.{pin}: clock needs one bit and positive frequency")
    contracts = spec.get("functional_contracts", {})
    if not isinstance(contracts, dict) or not isinstance(contracts.get("connections", []), list):
        raise ValueError("invalid functional connections")
    for connection in contracts.get("connections", []):
        if not isinstance(connection, dict):
            raise ValueError("invalid connection")
        source = connection.get("source")
        destination = connection.get("destination")
        if not isinstance(source, str) or not isinstance(destination, str):
            raise ValueError("connection requires source and destination")
        if source not in interfaces or destination not in interfaces:
            issues.append(f"unresolved connection: {source} -> {destination}")
            continue
        driver, load = interfaces[source], interfaces[destination]
        if driver.get("direction") == "in" or load.get("direction") == "out":
            issues.append(f"invalid connection direction: {source} -> {destination}")
        if driver.get("width_bits") != load.get("width_bits"):
            issues.append(f"connection width mismatch: {source} -> {destination}")
    constraints = spec.get("global_constraints", {})
    if not isinstance(constraints, dict):
        raise ValueError("invalid global_constraints")
    pending = constraints.get("unresolved_requirements", [])
    if not isinstance(pending, list) or not all(isinstance(x, str) and x.strip() for x in pending):
        raise ValueError("invalid unresolved_requirements")
    issues.extend(f"unresolved: {item}" for item in pending)
    return issues


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    args = parser.parse_args()
    try:
        findings = validate(json.loads(args.spec.read_text(encoding="utf-8-sig")))
    except (OSError, ValueError) as error:
        findings = [str(error)]
    print(json.dumps({"status": "needs_review" if findings else "fields_checked", "findings": findings}))
    raise SystemExit(bool(findings))

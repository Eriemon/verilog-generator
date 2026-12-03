"""Normalize public parameter identifiers in an authored spec draft, scoped to each module."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import tempfile


def config_name(name):
    if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
        return None
    suffix = name.upper().removeprefix("C_").lstrip("_")
    return "C_" + suffix if re.fullmatch(r"[A-Z0-9][A-Z0-9_]*", suffix) else None


# Keep string literals, escaped identifiers, system functions, based numbers and
# qualified/formal names intact. ASCII identifier boundaries also work inside Chinese prose.
TOKENS = re.compile(
    r'''"(?:\\.|[^"\\])*"|\\\S+|(?:\d[\d_]*)?'[sS]?[bBoOdDhH][ \t]*[\da-fA-F_xXzZ?]+'''
    r'''|\d[\d_]*(?:\.\d[\d_]*)?(?:[eE][+-]?\d[\d_]*)?|(?<!\.)\.[A-Za-z_][\w$]*|\$[A-Za-z_][\w$]*|[A-Za-z_][\w$]*''',
    re.ASCII,
)


def rename_module(module, ports, names, cases):
    def text(value):
        if isinstance(value, str):
            return TOKENS.sub(lambda match: names.get(match[0], match[0]), value)
        return value

    def fields(row, keys):
        for key in keys.split():
            if key in row:
                value = row[key]
                row[key] = [text(v) for v in value] if isinstance(value, list) else text(value)

    fields(module, "description clock_reset cycle_behavior constraints corner_cases")
    for row in module["parameters"]:
        if row.get("name") in names:
            row["name"] = names[row["name"]]
        fields(row, "default range meaning affects")
    for port in ports:
        if isinstance(port, dict):
            fields(port, "width role condition")
    for section, keys in (("bus_interfaces", "revision transfer"),
                          ("implementation", "inputs behavior"), ("timing_diagrams", "feature initial_state input_condition effect")):
        rows = module.get(section, [])
        for row in rows if isinstance(rows, list) else ():
            if isinstance(row, dict):
                fields(row, keys)
    for index, case in enumerate(cases if isinstance(cases, list) else ()):
        if not isinstance(case, dict):
            continue
        fields(case, "description effect")
        overrides = case.get("parameters")
        if isinstance(overrides, dict):
            updated = {names.get(key, key): text(v) for key, v in overrides.items()}
            if len(updated) != len(overrides):
                raise ValueError(f"{module.get('name')}.model_cases[{index}].parameters: 改名后有重复覆盖键")
            case["parameters"] = updated


def normalize_draft(path, *, expected_sha256=None):
    """Write all safe renames together, before preview hashing. A clean draft is byte-identical."""
    path = Path(path)
    raw = path.read_bytes()
    if expected_sha256 is not None and hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ValueError("规格在参数改名开始前已改变，请重新调度")
    document = json.loads(raw.decode("utf-8-sig"))
    if not isinstance(document, dict):
        raise ValueError("规格顶层应为 JSON 对象")
    modules = document.get("modules", [document])
    changes = []
    for i, module in enumerate(modules if isinstance(modules, list) else ()):
        params = module.get("parameters") if isinstance(module, dict) else None
        if not isinstance(params, list):
            continue
        originals = [p.get("name") for p in params if isinstance(p, dict)]
        names = {n: wanted for n in originals if (wanted := config_name(n)) and n != wanted}
        if not names:
            continue
        if any(not isinstance(p, dict) for p in params):
            raise ValueError(f"modules[{i}].parameters: 参数条目必须为对象")
        for j, n in enumerate(originals):
            if n not in (None, "") and not config_name(n):
                raise ValueError(f"modules[{i}].parameters[{j}].name: {n!r} 没有可安全转换的功能名")
        ports = module.get("ports", [])
        if "ports" not in module and isinstance(module.get("interfaces"), dict):
            ports = module["interfaces"].get("ports", [])
        ports = ports if isinstance(ports, list) else []
        signals = {p["name"] for p in ports if isinstance(p, dict) and isinstance(p.get("name"), str)}
        for block in module.get("implementation") or []:
            if isinstance(block, dict) and isinstance(block.get("drives"), list):
                signals.update(v for v in block["drives"] if isinstance(v, str))
        destinations = [names.get(n, n) for n in originals if n]
        for old, new in names.items():
            if destinations.count(new) != 1 or {old, new} & signals:
                raise ValueError(f"modules[{i}].parameters: {old} → {new} 存在同名声明，无法安全改名")
        cases = module.get("model_cases", [])
        if "modules" in document and module.get("name") == document.get("model_top", module.get("name") if len(modules) == 1 else None):
            cases = document.get("model_cases", [])
        rename_module(module, ports, names, cases)
        changes.append({"module": module.get("name", module.get("module_name")), "renamed": names})
    if changes:
        if path.is_symlink():
            raise ValueError("规格文件是符号链接，无法自动写回")
        result = json.dumps(document, ensure_ascii=False, indent=2) + "\n"
        if b"\r\n" in raw:
            result = result.replace("\n", "\r\n")
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
            temporary = Path(handle.name)
        try:
            temporary.write_bytes(result.encode("utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8"))
            temporary.chmod(stat.S_IMODE(path.stat().st_mode))
            if path.read_bytes() != raw:
                raise ValueError("规格在参数改名期间已改变，请重新调度")
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)
    return changes

"""按已确认的场景运行独立 Python 模型，检查锚点并产生逐拍 golden。"""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from verilog_generator.specs.specification import identifier, load_spec, validate_contract


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def cases_for(spec):
    doc = json.loads(Path(spec).read_text(encoding="utf-8-sig"))
    modules = load_spec(spec)
    return validated_cases(doc, modules)


def validated_cases(doc, modules):
    """Use the same loaded modules for the golden contract and the review preview."""
    if doc.get("schema") != "readable-verilog-spec":
        validate_contract(modules)
    name = doc.get("model_top") or (next(iter(modules)) if len(modules) == 1 else None)
    if name not in modules:
        raise ValueError("多模块规格须指定 model_top")
    if not modules[name][0].get("cycle_behavior"):
        raise ValueError("请先写明可观察行为和采样时刻 cycle_behavior")
    pins = modules[name][1]
    outputs = {p["name"] for p in pins if p["direction"] in ("output", "inout")}
    cases = modules[name][0].get("model_cases")
    if not isinstance(cases, list) or not cases or not outputs:
        raise ValueError("规格须包含可观察输出和非空 model_cases")
    seen = set()
    for case in cases:
        label = identifier(case["id"])
        steps, checks = case["inputs"], case["checks"]
        if label in seen or not isinstance(steps, list) or not steps or not all(isinstance(s, dict) for s in steps):
            raise ValueError(f"重复场景或无逐拍输入: {label}")
        if not isinstance(checks, list) or not checks:
            raise ValueError(f"场景缺少独立预期检查点: {label}")
        for check in checks:
            i, values = check["cycle"], check["outputs"]
            if type(i) is not int or not 0 <= i < len(steps) or not isinstance(values, dict) or not values or values.keys() - outputs:
                raise ValueError(f"无效检查点: {label}/{i}")
        seen.add(label)
    return doc, cases, outputs


def dependency_hashes(document, model):
    """Only a declared, complete set of deterministic file inputs permits cache reuse."""
    if "model_dependencies" not in document:
        return None
    entries = document["model_dependencies"]
    if not isinstance(entries, list):
        raise ValueError("model_dependencies 须列出相对模型目录的输入文件；独立模型填 []")
    root = Path(model).resolve().parent
    hashes = {}
    for name in entries:
        if not isinstance(name, str) or not name.strip() or Path(name).anchor:
            raise ValueError(f"无效模型依赖路径: {name!r}")
        path = (root / name).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError(f"缺少模型目录内的依赖文件: {name}")
        hashes[path.relative_to(root).as_posix()] = digest(path)
    return hashes


def run_model(spec, model, timeout=60):
    spec_hash, model_hash = digest(spec), digest(model)
    doc, cases, outputs = cases_for(spec)
    dependencies = dependency_hashes(doc, model)
    contract = {k: v for k, v in doc.items() if k != "model_cases"}
    trace = []
    for case in cases:
        label = case["id"]
        stimulus = {k: v for k, v in case.items() if k != "checks"}
        entry = Path(model).resolve()
        # Keep -I and expose only explicitly declared Python helpers, never the whole workspace.
        with tempfile.TemporaryDirectory() as directory:
            command = [sys.executable, "-IB", "-X", "utf8"]
            helpers = [name for name in dependencies or () if name.endswith(".py")]
            for name in helpers:
                dest = Path(directory, name)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(entry.parent / name, dest)
            if helpers:
                command.extend(["-c", "import runpy, sys\nsys.path.append(sys.argv.pop(1))\n"
                                "runpy.run_path(sys.argv[1], run_name='__main__')", directory])
            result = subprocess.run([*command, str(entry)], cwd=entry.parent,
                                    input=json.dumps({"spec": contract, "case": stimulus}),
                                    capture_output=True, encoding="utf-8", timeout=timeout)
        if result.returncode:
            return {"passed": False, "case": label, "error": result.stderr.strip() or f"model exit {result.returncode}"}
        rows = json.loads(result.stdout)
        if isinstance(rows, dict) and isinstance(rows.get("spec_question"), str) and rows["spec_question"].strip():
            return {"passed": False, "case": label, "spec_question": rows["spec_question"]}
        if not isinstance(rows, list) or len(rows) != len(case["inputs"]):
            raise ValueError(f"{label}: 模型输出须与输入拍数一致")
        for i, row in enumerate(rows):
            if not isinstance(row, dict) or row.keys() != outputs:
                raise ValueError(f"{label}/{i}: 输出名称不符合接口 {sorted(outputs)}")
            trace.append({"case": label, "cycle": i, "outputs": row})
        for check in case["checks"]:
            for pin, expected in check["outputs"].items():
                actual = rows[check["cycle"]][pin]
                if json.dumps(actual, sort_keys=True) != json.dumps(expected, sort_keys=True):
                    return {"passed": False, "case": label, "cycle": check["cycle"], "port": pin,
                            "expected": expected, "actual": actual}
    if (spec_hash, model_hash, dependencies) != (digest(spec), digest(model), dependency_hashes(doc, model)):
        raise ValueError("运行期间规格或模型已变更，请重跑")
    return {"passed": True, "spec_sha256": spec_hash, "model_sha256": model_hash, "model_dependencies": dependencies, "trace": trace}


if __name__ == "__main__":
    from verilog_generator.__main__ import main
    sys.exit(main(["run-model", *sys.argv[1:]]))

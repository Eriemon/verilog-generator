"""使用 Icarus Verilog 编译并按请求执行 testbench。"""
from pathlib import Path
import json
import os
import re
import shutil
import subprocess
import tempfile
import sys


def trace_values(stdout):
    """Yield JSON values from simulator stdout; retain legacy scalar traces."""
    for number, line in enumerate(stdout.splitlines(), 1):
        if not line.startswith("RVG_TRACE "):
            continue
        payload = line[len("RVG_TRACE "):]
        try:
            yield json.loads(payload)
        except json.JSONDecodeError as error:
            prefix = payload[:error.pos]
            case = re.search(r'"case"\s*:\s*("(?:[^"\\]|\\.)*")', prefix)
            cycle = re.search(r'"cycle"\s*:\s*(\d+)', prefix)
            field = re.search(r'"([^"]+)"\s*:\s*$', prefix)
            where = f"case={case[1] if case else '?'} cycle={cycle[1] if cycle else '?'} port={field[1] if field else '?'}"
            raise ValueError(f"RVG_TRACE stdout 行 {number} 列 {error.colno} {where}: {error.msg}；"
                             "TB 须输出合法 JSON，四态值用字符串，无效载荷可输出 null。") from error


def failure_line(lines, marker):
    """Explicit failure wins even when vvp exits normally after $finish."""
    pattern = re.compile(r"^(?:" + re.escape(marker or "FAIL") + r"|(?i:\w+_FAIL|FAIL|ERROR|FATAL))(?=[:\s]|$)")
    return next((line.strip() for line in lines if pattern.match(line.strip())), None)


def probe_sources(files, top, includes, directory, probe):
    """Prefix each executed trace with a simultaneous read of the DUT's actual port values."""
    import pyslang
    from pyslang import ast
    from verilog_generator.rtl.parse import parse_files
    manager, tree = parse_files(files, includes)
    options = ast.CompilationOptions()
    options.topModules = {top}
    comp = ast.Compilation(pyslang.Bag([options]))
    comp.addSyntaxTree(tree)
    benches = {Path(p).resolve() for p in probe["bench"]}
    sites = {}
    instances = {}

    def collect(node):
        if isinstance(node, ast.GenerateBlockSymbol) and node.isUninstantiated:
            return ast.VisitAction.Skip
        if isinstance(node, ast.InstanceSymbol) and node.definition.name == probe["dut"]:
            if node.parentScope.containingInstance is not None:
                instances[node.hierarchicalPath] = {p.name: p.value for p in node.body.parameters}
        if not isinstance(node, ast.CallExpression) or node.subroutineName not in ("$display", "$write", "$strobe"):
            return
        if not node.arguments or not isinstance(node.arguments[0], ast.StringLiteral):
            return
        literal = node.arguments[0]
        if literal.value.startswith("RVG_TRACE "):
            start, end = literal.sourceRange.start, literal.sourceRange.end
            path = Path(manager.getFullPath(start.buffer)).resolve()
            if path in benches and start.buffer == end.buffer:
                sites.setdefault(path, set()).add((start.offset, end.offset))

    comp.getRoot().visit(collect)
    probe["instances"] = instances
    signals = [f"{path}.{pin}" for path in instances for pin in probe["pins"]]
    if not signals or not sites:
        return files  # Preserve the original compiler/trace diagnostic, then fail the binding check.
    prefix = ('"RVG_DUT ' + " ".join(["%b"] * len(signals)) + '\\n').encode()
    suffix = (", " + ", ".join(signals)).encode()
    compiled = list(files)
    for i, file in enumerate(files):
        source = Path(file).resolve()
        if source not in sites:
            continue
        data = source.read_bytes()
        for start, end in sorted(sites[source], reverse=True):
            literal = data[start:end]
            if not literal.startswith(b'"RVG_TRACE ') or not literal.endswith(b'"'):
                continue
            data = data[:start] + prefix + literal[1:] + suffix + data[end:]
        compiled[i] = Path(directory, f"tb_{i}.v")
        compiled[i].write_bytes(data)
    return compiled


def verify(files, top, includes, run, timeout, pass_marker=None, fail_marker=None, *,
           observed_trace=None, exact_pass=False, probe=None):
    if pass_marker is not None or fail_marker is not None:
        if not run or not (pass_marker or "").strip() or not (fail_marker or "").strip() or pass_marker == fail_marker:
            raise ValueError("自检须指定 --run 以及两个不同的非空 --pass-marker / --fail-marker")
    native = Path(sys.prefix, "tools", "iverilog")
    if (native / "Library/bin").is_dir():
        native = native / "Library"
    compiler = shutil.which("iverilog", path=str(native / "bin"))
    runtime = shutil.which("vvp", path=str(native / "bin")) if run else None
    if not compiler or (run and not runtime):
        raise ValueError("当前虚拟环境缺少 Icarus，请运行总技能下的 scripts/setup_environment.py；源码仓库入口为 tools/setup_environment.py")
    with tempfile.TemporaryDirectory(prefix="readable-verilog-") as directory:
        if probe is not None:
            files = probe_sources(files, top, includes, directory, probe)
        output = str(Path(directory, "simulation.vvp"))
        argv = [compiler, "-g2001", "-Wall", "-s", top, "-o", output]
        backend = native / "lib/ivl"
        # The Windows driver launches ivlpp/ivl through a shell; older builds
        # lose the quotes on an absolute -B path containing spaces.
        backend_cwd = backend if os.name == "nt" and backend.is_dir() and " " in str(backend) else None
        if backend.is_dir():
            argv.extend(["-B", "." if backend_cwd else str(backend)])
        if backend_cwd:
            argv.extend(["-I", str(Path.cwd())])
        for base in includes:
            argv.extend(["-I", str(Path(base).absolute())])
        argv.extend(str(Path(path).absolute()) for path in files)
        commands = [argv]
        if run:
            commands.append([runtime, *(["-M", str(backend)] if backend.is_dir() else []), output])
        results = []
        for cmd in commands:
            result = subprocess.run(cmd, cwd=backend_cwd if cmd is argv else None,
                                    capture_output=True, text=True, errors="replace", timeout=timeout)
            results.append({"command": cmd, "returncode": result.returncode, "stdout": result.stdout,
                            "stderr": result.stderr})
            if result.returncode:
                break
    passed = len(results) == len(commands) and results[-1]["returncode"] == 0
    self_check = None
    if (pass_marker or observed_trace is not None) and run and len(results) == 2:
        lines = (results[-1]["stdout"] + "\n" + results[-1]["stderr"]).splitlines()
        failed = failure_line(lines, fail_marker)
        # The legacy vector runner allows a trace without any success banner.
        if pass_marker or failed:
            success = False
            if pass_marker:
                suffix = "" if exact_pass else r"(?:\s+[A-Za-z_]\w*=\d+)*"
                pattern = re.compile(re.escape(pass_marker) + suffix)
                success = any(pattern.fullmatch(line.strip()) for line in lines)
            self_check = {"pass_seen": success, "fail_seen": bool(failed)}
            passed = passed and success and not failed
    verdict = "not_checked"
    if self_check is not None and (self_check["fail_seen"] or results[-1]["returncode"] == 0):
        verdict = "pass" if passed else "fail"
    report = {"passed": passed, "functional_verdict": verdict, "self_check": self_check, "stages": results, "trace_rows": 0}
    if self_check and self_check["fail_seen"]:
        report["failure_line"] = failed[:500]
    if run and len(results) == 2:
        try:
            for row in trace_values(results[-1]["stdout"]):
                report["trace_rows"] += 1
                if observed_trace is not None:
                    observed_trace.append(row)
        except ValueError as error:
            report.update(passed=False, functional_verdict="fail", trace_error=str(error))
    return report


if __name__ == "__main__":
    from verilog_generator.__main__ import main
    sys.exit(main(["verify", *sys.argv[1:]]))

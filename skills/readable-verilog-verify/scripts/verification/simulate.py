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


def verify(files, top, includes, run, timeout, pass_marker=None, fail_marker=None, *, observed_trace=None):
    if pass_marker is not None or fail_marker is not None:
        if not run or not pass_marker or not fail_marker or pass_marker == fail_marker:
            raise ValueError("自检须指定 --run 以及两个不同的非空 --pass-marker / --fail-marker")
    native = Path(sys.prefix, "tools", "iverilog")
    if (native / "Library/bin").is_dir():
        native = native / "Library"
    compiler = shutil.which("iverilog", path=str(native / "bin"))
    runtime = shutil.which("vvp", path=str(native / "bin")) if run else None
    if not compiler or (run and not runtime):
        raise ValueError("当前虚拟环境缺少 Icarus，请运行总技能下的 scripts/setup_environment.py；源码仓库入口为 tools/setup_environment.py")
    with tempfile.TemporaryDirectory(prefix="readable-verilog-") as directory:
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
    if pass_marker and len(results) == len(commands):
        lines = (results[-1]["stdout"] + "\n" + results[-1]["stderr"]).splitlines()
        def observed(marker):
            return any(line.strip() == marker or line.strip().startswith(marker + " ") for line in lines)
        self_check = {"pass_seen": observed(pass_marker), "fail_seen": observed(fail_marker)}
        passed = passed and self_check["pass_seen"] and not self_check["fail_seen"]
    verdict = "not_checked"
    if self_check is not None and (self_check["fail_seen"] or results[-1]["returncode"] == 0):
        verdict = "pass" if passed else "fail"
    report = {"passed": passed, "functional_verdict": verdict, "self_check": self_check, "stages": results, "trace_rows": 0}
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

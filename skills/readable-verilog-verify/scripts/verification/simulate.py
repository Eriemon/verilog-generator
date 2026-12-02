"""使用 Icarus Verilog 编译并按请求执行 testbench。"""
from pathlib import Path
import shutil
import subprocess
import tempfile
import sys


def verify(files, top, includes, run, timeout, pass_marker=None, fail_marker=None):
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
        if backend.is_dir():
            argv.extend(["-B", str(backend)])
        for base in includes:
            argv.extend(["-I", str(base)])
        argv.extend(str(path) for path in files)
        commands = [argv]
        if run:
            commands.append([runtime, *(["-M", str(backend)] if backend.is_dir() else []), output])
        results = []
        for cmd in commands:
            result = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=timeout)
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
    return {"passed": passed, "functional_verdict": verdict, "self_check": self_check, "stages": results}


if __name__ == "__main__":
    from verilog_generator.__main__ import main
    sys.exit(main(["verify", *sys.argv[1:]]))

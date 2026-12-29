"""Keep an evidence record when environment setup or simulation cannot finish."""
from pathlib import Path
import subprocess


def write_blocked(path, command, diagnostic):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    message = str(diagnostic)
    if isinstance(diagnostic, subprocess.CalledProcessError) and diagnostic.stderr:
        stderr = diagnostic.stderr
        message += "\n" + (stderr.decode(errors="replace") if isinstance(stderr, bytes) else stderr)
    # The requested response file may already contain the user's analysis or diff.
    with path.open("a", encoding="utf-8") as file:
        file.write("\n## 验证受阻\n\n本次验证未完成，功能修复待验证。\n\n")
        file.write("执行命令\n\n    " + subprocess.list2cmdline(list(map(str, command))).replace("\n", "\n    ") + "\n\n")
        file.write("工具诊断\n\n    " + message.strip().replace("\n", "\n    ") + "\n\n")
        file.write("| 失配拍号 | 信号 | 期望 | 实际 |\n|---|---|---|---|\n"
                   "| 未取得有效对拍结果 | — | — | — |\n\n")
        file.write("本次受阻记录未产生 RTL 修改。修复上述阻塞后，使用同一源码和激励复验。\n")
    return path.resolve()


def record_simulation_blocker(report, simulation, destination):
    """A checker mismatch is a result; process errors and unusable traces are blockers."""
    stage = simulation["stages"][-1]
    if (simulation.get("self_check") or {}).get("fail_seen") and not simulation.get("trace_error"):
        return
    if stage["returncode"] or simulation.get("trace_error"):
        diagnostic = simulation.get("trace_error") or stage["stderr"] or stage["stdout"] or f"Exit {stage['returncode']}"
        report["blocked_markdown"] = str(write_blocked(destination, stage["command"], diagnostic))

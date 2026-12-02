"""从仓库入口配置开发环境，复用总技能内随包发行的启动器。"""
from pathlib import Path
import runpy
import sys


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    bootstrap = root / "skills/readable-verilog-generator/scripts/setup_environment.py"
    sys.exit(runpy.run_path(str(bootstrap))["main"](root))

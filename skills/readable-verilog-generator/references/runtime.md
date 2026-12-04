# 共用运行环境

从安装结果的 target 取得总技能目录。环境或安装布局需要诊断时，在该目录执行一次：

```powershell
python -B scripts/check_environment.py
```

从源码仓库根可运行 `python -B skills/readable-verilog-generator/scripts/check_environment.py`。结果中的 checks.python.interpreter 是后续 CLI 使用的解释器。自检检查技能入口和配套资源、锁定依赖实际导入、Icarus 编译与运行、WaveDrom 转 SVG 及文档导出依赖。完整自检有缺项则退出 1，按本次任务需要处理相关项。文档后端检测范围为 Markdown 转换与 Office 可发现性。

正常安装使用总技能的 `.venv/Scripts/python.exe`（Windows）或 `.venv/bin/python`（Linux/macOS）；各子技能命令中的 python 均指该解释器。日常调用直接复用已知解释器。如果只需取得解释器路径，运行 `python -B scripts/setup_environment.py --check`；更换安装位置、改变环境或出现相关错误时再检查。

安装结束时检查总技能下已有的 `.venv`：通过则列出已验证的锁定依赖并直接复用；失败则显示诊断并询问修复。交互选择 y 可创建缺失的环境或修复已有环境。以后各 RTL 工程共用。跳过后可在普通终端运行 `python -B $setup --env-dir "$skill/.venv"` 补建。默认查找顺序是总技能内的环境、该安装位置已有的旧缓存环境。源码版使用 `python tools/setup_environment.py --check` 查仓库环境。

沙箱只允许写工程目录时，指定一个可持续使用的位置：`$env:READABLE_VERILOG_ENV = 'F:\path\to\verilog-env'`，或在配置和检查时传同一个 `--env-dir`。环境已在普通终端配置好时，沙箱只需读取它。

Windows x64 完整套件自带 Icarus，CPython 3.11 的 wheel 位于 assets/offline/windows-x64-cp311/wheelhouse/。Windows 无本地 Icarus 时从固定上游下载并校验后安装。显式 `--icarus-prefix` 可选其他已安装的版本。安装失败仍给出用户要求的 Markdown 和未验证项。

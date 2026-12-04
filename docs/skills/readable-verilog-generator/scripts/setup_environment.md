# 隔离环境初始化

安装器检查或配置环境时会转发本脚本的诊断。`configure` 用英文指出缺失的解释器、Icarus 后端或依赖；隔离解释器中的探针保留实际版本和导入路径。`--check` 成功时仍只输出解释器路径，供调用方读取。

环境探针在目标解释器内逐项核对 requirements.txt 的版本、distribution 安装位置和实际导入路径，并用 pyslang 解析一个最小模块以加载原生绑定。pyslang 及其 nanobind-backend 均显式锁定，缺失或从全局 Python 意外导入会进入依赖修复分支。已健康的环境只运行探针。图文出版复用 PowerShell 7 的 Markdown 解析及 Word 或 LibreOffice；这些是外部程序，不由 pip 安装。

`environment_path` 优先使用 `--env-dir` 或 READABLE_VERILOG_ENV。源码版默认仓库 .venv；安装版默认在总技能的 .venv 创建或复用解释器。若仅有旧缓存，则按总技能绝对路径的原目录键继续使用。安装后的交互确认会显式选择技能内的 .venv。不同工程调用同一个安装位置时得到同一解释器。

`probe_python` 在隔离的目标解释器内核对 sys.prefix、锁定依赖的版本、实际可导入的 pyslang，以及套件代码来源。`configure` 对健康环境直接返回解释器路径。需要配置时，`setup_lock` 序列化同一目录的写入；锁随进程退出释放。依赖缺失才调用目标解释器的 pip；绑定失效时更新专属 .pth。只读 `--check` 成功时 stdout 只含解释器路径，未就绪时退出 1。

`binaries` 识别原生发行包与 conda Library 布局。`configure_icarus` 复用已有私有工具、显式 prefix、随包归档或 PATH 工具。Windows x64 缺包且无可用工具时，`install_windows_archive` 从固定上游下载、校验 SHA-256，只展开 bin 和 lib/ivl，在临时目录完成编译和 vvp 自检再发布。其他平台沿用原安装方式。Windows 配套 ZIP 同时携带已锁定的 CPython 3.11 wheels，使用 --no-index；纯文本路径的子进程输出显式使用 UTF-8。--check 保持只读，正式安装失败将命令及报错写入工程 output 或 --blocked-markdown 指定文件。

probe_python 为每个失败依赖输出锁定名称和版本，并继续检查其余库。pyslang 的导入检查还会解析一个最小模块。任意依赖失败时用状态 4 进入 pip 修复；套件导入路径错误单独报告。只读检查缺解释器或 Icarus 时显示对应路径。

需要修复依赖而目标环境未初始化 pip 时，先由目标解释器执行标准库 ensurepip，再按现有 wheelhouse 或在线配置安装。健康环境和只读检查不执行这一步。

probe_python 返回子进程结果。配置流程使用 returncode；一键自检捕获目标解释器的诊断，直接复用同一套依赖与绑定检查。

DSH npm 套件在包含 cordis.patch.yml 的包根携带 assets/offline/windows-x64-cp311/wheelhouse。匹配 Windows x64 CPython 3.11 时自动使用该位置，显式 --wheelhouse 优先。

WorkBuddy 轻量包不附 wheel；可用 --wheelhouse 明确指定标准套件的离线目录。如果管理员另外在插件根部署了 Windows CPython 3.11 wheelhouse，则按相同平台条件自动发现。

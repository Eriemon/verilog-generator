# 套件打包与安装

包内保留两份首页引用的八家 EDA 专题对照表及其相对链接目标。源码回执对 AL 工程、FDC 约束和 VCD 采集样例按文本校验，使同一示例在不同换行配置的检出树中得到相同摘要。

`source_digest` 对随技能分发的文本型工程片段（IPC、CWC、GPRJ、IDF、AOC、HPR、RDF、XML）与 CSV 报告进行 LF 归一后计算源码回执。不同平台的文本换行因此不改变内容身份；发行包仍按实际载荷字节校验。

`members` 将源目录中的每个厂商专题作为独立安装成员递归收集，只将该专题的脚本和示例安装到对应技能目录。`payload_files` 将各厂商分组的 README 随源码包分发；平台安装清单只注册子技能。

在 Git 工作区执行 `--write-source-receipt` 时先按 [SKILL.md 正文历史](skill_versions.md)同步各技能的元数据，再计算源码摘要。发行回执包含版本维护脚本和相应说明；正常安装和解压包校验使用已记录的版本。

v3.4.0 的交互菜单和显式平台检查共用 platforms.json，支持 Codex、Claude、Gemini 和 DeepSeek；默认安装包只附带 DSH 插件说明。

`main` 对三个安装入口统一使用英文显示平台选择、安装结果和环境提示。首次安装询问是否创建共享环境，已存在但校验失败时询问是否修复。报错保留实际文件路径和依赖名称，便于直接找到失败位置；`--json` 仍输出原有结构。

bus 成员携带目录脚本、十份族索引、索引所列的协议/变体独立设计页，以及 UART、Video、BT.656 与 ADC 的 WaveJSON 和 SVG。打包时从各族索引核对所指页面是否随技能分发；Python wheel 也包含相同的资料层次。

真实安装完成后，如总技能目录内已有 .venv，安装器立即调用已安装环境脚本的只读检查。报告区分 not_created、ready、incomplete，并在 incomplete 时返回具体诊断。健康环境输出 verified_requirements 并直接复用；交互选择 y 使用既有配置流程修复。拒绝修复或非交互检测到已有环境不完整时退出 1。预演不执行探针。打包时逐项匹配 requirements.txt 的包名、锁定版本与 wheel 文件名，缺少任一锁定依赖即拒绝构建离线包。

workspace 和 manual 两个专项随套件安装；manual 带 Python 清单、Markdown 发布器、PowerShell 转换脚本及逐文件编写规范。Word 或 LibreOffice 使用本机现有安装。

debug 子技能携带源定位脚本及常见故障索引，成员校验会核实两者随安装目录发布。

format 子技能随包携带 render.py 和 regions.py，安装成员检查同时核对这两个文件，确保独立区域检查入口可用。

默认打包把仓库 assets/offline/windows-x64-cp311/wheelhouse 中的锁定 wheel 复制到发布包同一相对位置，并逐文件记录摘要。仅生成一套技能、一组根目录安装入口和一份发布回执。安装到 Windows x64 CPython 3.11 时，将这些 wheel 随总技能部署，供 setup_environment.py 使用。显式指定其他 wheel 目录仍可定制目标环境。

三个安装入口由 `main` 统一选择平台。终端中省略平台参数时，按 `platforms.json` 顺序列出编号，只安装到选中的一个平台。空输入、无效编号或取消都会在写入前退出。显式指定平台会跳过菜单。JSON 模式和非终端输入须显式指定平台。打包无需选择平台。真实交互安装在各技能落盘后根据状态决定是否询问创建或修复总技能下的 `.venv`。确认时复用已安装的 setup_environment.py，并传入实际目标下的 .venv。默认跳过。打包、预演、JSON 和无人值守安装均不弹出环境询问。配置失败保留已交付的技能，返回环境脚本的退出码，并给出单独重试命令。

目标平台默认根由 `skills/readable-verilog-generator/scripts/verilog_generator/resources/platforms.json` 定义。显式 `--platform-root` 指定 harness 根目录；`--target-dir` 指定总技能实际安装目录，目录名由调用者选择，其余专项技能安装在其同级。暂存、替换、回滚使用同一目标映射。发布源与成员目录不得重叠，同一物理位置不能同时承载两个成员或安装锁。

升级时将原有 `.venv` 作为一个目录迁移到同位置的新总技能，并在失败回滚时还原。安装器不遍历或复制虚拟环境内的解释器、链接和原生工具。

`members` 从各成员的 SKILL.md 校验身份，有脚本的技能按自己的 scripts/ 相对路径携带实现，FSM 和 always 技能携带指导并复用 review 的检查器。spec 技能携带参数化模板，model 技能携带场景运行器。总技能另含流程调度器、共享解析器、requirements.txt 和 scripts/setup_environment.py。`files_below` 枚举普通文件并拒绝链接，`digest` 生成 SHA-256。`package` 在暂存目录构造发布载荷、保全安装入口、元数据与图片后写出回执。`install` 先比对载荷清单，按目标暂存各成员，再替换并校验；保留未列出的用户文件，失败时回滚。`main` 复用平台目录配置和原三个入口的参数。

安装清单检查总线技能的 scripts/interfaces/ports.py。族页的链接可以包含点号，使 USB3.0 的详情同样参与打包检查。

FPGA 子技能携带器件族入口和三个资源参考页。打包时核对四个文件并按技能目录安装，共用现有运行环境。

总线索引、协议页和配套波形随总线技能的 references/profiles 分发。升级时按旧安装记录移除已迁移的文件，并向上清理因此变空的目录；遇到用户保留的文件即停止清理。

真实安装调用已安装手册技能的 -CheckDependencies。document_export.status 为 detected 或 unavailable，detail 记录转换器、后端或诊断。这个独立能力检查不修改系统软件，缺失时保留 RTL 安装。预演与打包跳过检查。

成员表、布局核对函数 layout_issues 和文档探针与总技能的 scripts/check_environment.py 共用。正常安装不重复运行整套自检。

发布包根目录以 README.md 为中文首页，以 README-EN.md 为英文入口。Python 包的项目介绍读取同一份中文首页。

独立技能包附带第三方 DSH 安装说明，插件归档由独立构建命令产生。

main 根目录的 RELEASE_RECEIPT.json 含 scope=source。发布维护时运行 python tools/install_suite.py --write-source-receipt 更新；payload_files 与独立打包共用安装文件清单。源码收据按 LF 规范化指定文本文件后比对 SHA-256，二进制仍逐字节校验。额外开发文件不进入目标，新增或缺失的技能文件会使清单比对失败。独立 ZIP 使用原来的完整逐字节收据。

`payload_files` 从默认套件的公开清单中排除本地市场及插件清单，`files_below` 跳过各层 `.codebuddy-plugin/`；打包和源码回执使用同一范围。

`payload_files` 将 assets/offline/windows-x64-icarus 下的二进制归档、对应源码、构建脚本和许可证纳入发行回执。Windows x64 的 `install` 按同一受校验清单部署到总技能 offline/，交给 setup_environment.py 创建实际运行环境。

覆盖安装用 `rtl_upgrade_source` 检查旧 RTL 实现目录。只匹配完整目录名 `readable-verilog-generate`。有安装回执时，检查其 files 映射和实现技能身份；无回执的手工安装必须同时具有 YAML 头中的原技能名及本目录的 `scripts/workflows/full.py`。回执损坏、身份不明、源目标重叠或新旧目录并存都会报告具体路径，保留现有安装。用户刻意将总调度器安装在旧名目录时，通过总调度器自己的入口名识别。

真实升级持有安装锁后确定迁移源，预演只读返回相同的 from/to 信息。暂存以旧目录为底本，保留额外文件与本地环境，再覆盖新版受管文件。回滚时已备份的内容和环境恢复到各自原路径，旧 RTL 目录也恢复旧名。成功后用户文件随新目录保留，不列入安装器的受管文件清单。generate-block 和总调度器各自按原成员路径升级。

## Windows 上正在使用的技能目录

覆盖同名技能时，安装器先尝试原有的整目录切换。若 Windows 拒绝备份目录（错误 5、32 或 33），`update_locked_skill` 使用已校验的暂存文件，在原目录核对受管文件的实际字节。内容相同的文件保持原位；需要更改的文件先备份再替换，新增文件及目录登记撤销动作。上版回执中已退役、且实际从暂存区移除的文件也有备份。自定义文件和共享环境留在原处，安装回执最后更新。

成功时，报告的 `updated_in_place` 列出使用该路径的技能。必须改动的文件本身拒绝访问时，错误给出该路径；本次已完成的文件操作和其他技能的切换一起回滚。若旧 RTL 目录须迁移为新名称，其改名失败仍按原事务回滚。

原理图随独立技能目录分发。source_digest 以 LF 归一化 JavaScript、HTML 和 CSS 的文本换行，避免跨平台检出导致网页和离线引擎校验不一致。实际安装包仍校验原始字节。Python 包在 pyproject.toml 将 schematic 及其 web 资源映射到同一包目录树。

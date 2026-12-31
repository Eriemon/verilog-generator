# 安装与运行环境一键检查

`ADDITIONAL_VENDOR_TASKS` 按软件、器件和原生接口登记新增专题。`ADDITIONAL_ENTRY_POINTS` 为每项声明必需的独立脚本；与 examples/workflows.md 一并纳入 REQUIRED，误删任一入口会阻止打包。

`VENDOR_GROUPS` 将 Lattice、Libero、Fuxi 下的专题分别登记为独立成员。各组的专项数量由可核实的原生流程决定。

`NATIVE_WORKFLOW_FILES` 按厂商和专题登记有原生入口的 Tcl、HMIC 解码脚本、LSE 启动脚本，以及四个能读取 VCD 的技能各自的适配器与波形样例。源码目录与扁平安装位置使用同一组相对路径检查；未登记的兄弟技能不参与运行。

spec 的必需脚本包含 scripts/specs/parameter_names.py，供打包和安装自检验证命名校验与草稿写回的共同依赖。

PDS 以独立专题名称登记，每项的 REQUIRED 清单只包含该技能自己的脚本与输入。安装器使用 VENDOR_GROUPS 找到源码子目录，安装时将每个子技能放到平台技能根目录。父目录只含 README 和独立子目录。

PDS 的 IP 配置清单包括从模型创建 IDF、仿真与综合入口、顶层和完整 FIFO 自检台；插核清单包括综合网表选网、新建 FIC 及读回入口。缺少所属文件时安装布局检查返回相应路径。

REQUIRED 登记 classify 的独立技能入口。分类使用 spec、RTL 及共享的格式化和静态审查结果，随套件分发一份 SKILL.md。

`VENDOR_GROUPS` 将 PDS、TD、Gowin、eLinx、Efinity、Lattice、Libero 和 Fuxi 的独立技能名映射到源码分组。`skill_directory(root, name)` 在有厂商 README 的源码中选择分组下的技能，在安装树中选择同名顶层目录。`layout_issues` 按每个技能自己的名称和回执检查文件。厂商 README 仅用作索引。

流水化专项在 REQUIRED 中以空文件元组登记，安装及自检按同一清单检查入口 SKILL.md。示例随入口分发，复用现有 review 和 verify 工具。

`REQUIRED` 同时供安装器和 `layout_issues` 枚举成员。FSM 和 always 专项依靠各自的 SKILL.md，自动检查共用 review 的结构分析脚本，因此这两个成员的附加文件元组为空。缺少任一入口会在打包或环境自检时报告对应路径。

在已安装总技能目录用系统 Python 执行 `python -B scripts/check_environment.py`。从仓库开发环境执行时使用该脚本的仓库路径。可用 --env-dir 指定已有环境；默认复用初始化器的解析顺序。工具只在系统临时目录创建短期测试输入，不修复安装、下载软件或启动桌面 Word。

layout_issues 供打包和自检共用。它按技能名核对入口、必需脚本、资源和总线索引引用；有安装回执时还核对清单中文件的存在性。布局检查不重新计算所有文件的哈希。安装包校验仍由安装器负责。

main 汇总五项结果。Python 探针读取锁定版本并在目标解释器中实际导入和解析；Icarus 通过同一解释器的 verify 命令编译并运行临时模块；WaveDrom 转换一个最小时序图；check_document_export 调用手册技能的 -CheckDependencies，实际试转 Markdown 并探测后端。同一项失败不会阻断其它项。完整结果以 JSON 输出，包括可复用的解释器、失败原因与对应行动。全项通过退出 0，有缺项退出 1。

总技能在打包及布局自检时核对 existing_rtl.py，以确保既有工程的分类与源码提取入口可导入。总技能的必需文件还包括交付目标和阶段编排实现、宿主 Goal 调用说明，以确保安装后可恢复目标编排。

紧凑写法、分支化简和比较判断优化只携带技能入口。`REQUIRED` 中对应的空元组表示没有额外脚本；`layout_issues` 仍检查各自的 SKILL.md 及其名称，安装器从同一清单枚举并打包这些目录。

generate-block、function、task 是三个仅含 Markdown 的专项，列入 REQUIRED 后由安装器同目录分发，并由环境检查确认各自的 SKILL.md 存在。三者共用现有格式化与审查实现。

源码布局和安装时核对 review 随包提供 checks/procedural_paths.py，默认过程路径筛查与 review 共用已安装的 pyslang。

安装布局核对检查 `checks/comments.py` 随 review 分发，以便默认命令和编码交接均能执行注释验收。

Linux 调用 Bash 入口的 --check-dependencies，返回系统已存在的 Pandoc 与 Writer 或缺失项。Windows 仍探测 PowerShell 和选定的 Office 后端。

REQUIRED 将完整模块实现登记为 rtl-implement，核对其 workflows 脚本；generate-block 作为 Verilog 展开块规范单独检查。

REQUIRED 登记 readable-verilog-precision 的 scripts/precision/search.py，复用 layout_issues 的入口与文件检查。tools/install_suite.py 读取同一清单，打包时能定位新技能。环境检查不执行搜索，也不写入全局技能。

精度技能还要求 scripts/precision/replay.py 和 references/usage.md。前者提供候选模型适配与计分接口，后者给出精度输入和模型调用模板。缺少其中任一文件都应在套件布局检查中报告。

REQUIRED 同时登记 references/design-manual.md 和 references/source-manual.md。手册技能的完整设计说明与单文件维护规范随套件共同检查，避免缺失任一入口。

手册技能注册表要求 `scripts/manuals/evidence.py` 与出版入口同时存在。套件复制或独立打包遗漏盘点实现时，现有布局检查会报告缺失文件。

手册运行文件清单包含 metrics.py，缺少指标读取与表格展开模块时，环境自查在出版前报告安装不完整。

验证技能的必备文件包含 references/coverage-review.md。环境自查据此发现独立安装中缺少覆盖率判读规范的情况。

readable-verilog-format 的必备模块包括 styles.py。安装环境检查会报告缺少位宽转换或列布局实现的情况。

原理图技能的清单包含解析与服务脚本、交互和布局参考、网页以及离线布局引擎与许可证。layout_issues 按其余独立技能相同规则检查，未启用查看器时不创建服务。

原理图运行清单也检查 scripts/schematic/monitor.py。缺少该文件时不能启动工程监视，环境检查在运行前指出缺失路径。

环境清单将 scripts/schematic/parameters.py 与解析器、监视器和服务端一起检查，确保本地写回与重新展开所需模块已随原理图技能分发。

原理图运行清单同时验证 edits.py 与 revisions.py。前者定位源码，后者供网页和总调度共用。

工作台还检查 resets.py、workspace_edit.py 和 editor.js，以保证整页编辑、联动复位和双向回复所需文件随本地套件分发。

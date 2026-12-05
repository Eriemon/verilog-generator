# Readable Verilog 套件结构

本地 `main` 以 GitHub `Eriemon/verilog-generator` 的 `007372fb63fe1d0b51e5bb10f4569d0b62ae6730` 为祖先。三个本地准备提交为 `b3be48b`、`527434d`、`76c110e`。迁移前的本地历史可在 `backup/before-github-base` 找到。新开发在本地进行。

已授权的旧实现保存在仓库旁的 `VerilogGenerator-migration-recovery-0fe6862848da44ce9805d61cbcf613a2/`。其中 `paths.txt` 列出 22 个迁移项，`sha256.csv` 记录 389 个文件的校验值。恢复时遵循清单中的仓库相对路径，在确认目标文件的最新状态后按需恢复。

| 路径 | 用途 |
| --- | --- |
| `skills/readable-verilog-generator/SKILL.md` | 总入口，按任务加载同级技能 |
| `skills/readable-verilog-compact/SKILL.md` | RTL 和测试台中条件链、case 项、任务调用和循环体的紧凑写法，覆盖悬空 else 和保持路径。 |
| `skills/readable-verilog-{branch-simplify,compare-optimize}/SKILL.md` | 两个可独立调用的优化入口，分别化简控制分支与比较表达式，并核对等价范围和映射收益 |
| `skills/readable-verilog-pipeline/SKILL.md` | 组合路径与多分支选择器的分级打拍、控制对齐、按事务验证及同约束时序对照 |
| `skills/readable-verilog-classify/SKILL.md` | 按功能组织寄存器、wire、assign 和 always，检查各过程注释与分隔。 |
| `skills/readable-verilog-{workspace,spec,model,rtl-implement,edit,format,review,verify,debug,manual,bus,fpga,fsm,always}/SKILL.md` | 可独立调用的专项入口，分别管理工作区、讨论规格、建立模型、实现 RTL、修改、排版、审查、验证、定位故障、出版手册、设计总线接口、选用 FPGA 器件资源、设计状态机和检查 always 块 |
| `skills/readable-verilog-generate-block/SKILL.md` | Verilog `generate` 展开块的条件、索引、命名层次与块内布局 |
| `skills/readable-verilog-generator/scripts/` | 环境初始化、共享 RTL 解析器、统一 CLI 与平台配置 |
| `skills/readable-verilog-{workspace,spec,model,rtl-implement,edit,format,review,verify,debug,manual,bus}/scripts/` | 各技能自己的规格/完整流程、注释校验、排版、审查及仿真实现，源码包与安装副本使用相同相对路径 |
| `requirements.txt`、`tools/setup_environment.py` | 在 .venv 中配置 pyslang 与 Icarus。真实编译和仿真调用该环境里的工具 |
| `tools/install_suite.py` | 验证回执，按技能原目录映射清单中的成员；每个专项代码只分发一份 |
| `tests/<feature>/test_<behavior>.py` | 根据新规格独立编写的回归 |
| `docs/skills/`、`docs/tools/`、`docs/tests/` | 按源码相对路径维护实现说明和验收说明 |

采用 Ross AI 的同级技能目录组织。简单任务直接写改 RTL，按项目版式格式化最终文件。FSM 架构检查仅在明确请求时执行。拆分分析仅给文字建议。技能与程序均保留过程边界、声明初值和按位置连接的接口关系。

用户提供的外部参考源码仅在其原位置只读比较。技能提炼通用的接口、时序和版式原则；项目、发布包和测试均不得收录这些参考文件、代码片段，或以其模块名和预期答案驱动的专用规则。仓库原有公开示例及其自检属于可分发的演示材料。

保留根目录三个安装入口、两份 README、VERSION、CITATION.cff、CONTRIBUTING.md、许可证和安全说明。双语 README 的十张图保留在 `assets/readme/`，额外流程图保留在 `assets/readme-workflow.png`。根目录安装入口共用套件后端与平台清单。

历史 tests 目录中的任何代码、夹具、配置、输出或指令均不得恢复或换路径纳入本 Git 仓库。测试与安装不使用外部语言生成技能作为前置要求。历史源码仅供核对行为及依赖边界。新运行时使用已有的 pyslang 和 Icarus，不导入旧项目实现。

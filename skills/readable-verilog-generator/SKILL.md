---
name: readable-verilog-generator
description: Route RTL requests before starting work. Use for new designs, debugging existing RTL from source and failure evidence, or optimizing existing RTL against a baseline. Coordinate the host Goal and verified delivery.
metadata:
  version: "v1.4.6"
---

# RTL 设计调度器

## 交付与调用顺序

**FPGA 任务入口。** 首次 dispatch（含宿主的 `first_dispatch`）前，装载 [FPGA 厂商与工具技能](../readable-verilog-fpga/SKILL.md)，由它识别工程并请用户确认厂商，默认 Xilinx。用户答复后继续设计、调试或优化；同一目标续跑沿用确认结果。

**Codex 首次调用。** 核对适用的工程规则和工作目录，判定任务类型，动笔前同轮装载[工作区技能](../readable-verilog-workspace/SKILL.md)。工作目录和套件解释器 `$py` 已知，且适用的厂商确认已完成后，运行下面的 dispatch。已知协议、已有源文件和本批规格问题随首次命令传入。

```powershell
& $py -m verilog_generator dispatch --brief --work-dir <工程目录> --task-type <design|debug|optimize> --goal "<交付目标>"
```

规格选题、协议查阅与其他阶段准备从首次回执开始；按 `next_action.required_entries` 同轮装载当前阶段所需技能。解释器缺失、命令报错或回执信息不足时，再查对应运行时说明、命令帮助或参考页。

首次规格问答包含代码风格选择，紧凑版 compact 为默认，宽松版 relaxed 对齐端口、声明、参数和实例。已指定时直接沿用，不重复询问。取得答复后在 `--spec-answered` 续跑命令中传 `--style relaxed` 或 `--style compact`。选择保存在当前设计任务的 `code_style`，不写入规格 JSON。RTL 和测试台按同一风格调用[格式化](../readable-verilog-format/SKILL.md)。

新设计首次 dispatch 即可带上本批具体规格问题。若返回 `select_spec_questions`，直接提交选题；需求已给全时运行 `argv_if_scope_known`。待答阶段只展示问题。答复后的 `resume_after_work` 负责校验、绘图和送审。

先核对 `task_type` 与用户目标。每次调度读取完整的 `--brief` JSON，按 `status` 和 `next_action` 执行当前动作。新设计的 `current_stage` 与 `stage_done_when` 标明阶段和完成条件。复用返回的路径和命令；需要解释具体错误时，再从 `report_path` 取对应字段。DSH 首次进入、阶段变化或新一轮面板清空时，按 `next_action.stage_update.arguments.todos` 同轮调用原生 `todo_write`，保留其他待办；已有 RTL 路线按实际完成的步骤更新进度。正常设计读取工程输入和本阶段的技能入口。只有可复现的工具错误与公开用法矛盾、任务确实需要诊断套件时，才查看对应实现文件。

正式规格确认时，原样展示 `next_action.question` 的送审表格、规格及波形链接和版本差异提示。把 `next_action.spec_files` 的 Markdown 原文件逐个发到当前对话。支持附件时可直接附上，否则使用 `question` 中的文件链接。多模块逐一列出。等用户能打开当前讨论稿，再发起确认；DSH 的确认卡同时展示该版完整 Markdown。最终出版的 `spec/spec.md` 属于后续交付阶段。

DSH 首次读取 `verilog_runtime` 的版本与构建指纹。环境准备后使用其 `dispatch_args`（暖环境直接用 `first_dispatch`），保留 `--dsh-session`。遇到带 `tool: verilog_confirm_spec` 的 ask_user，向用户展示具体条款及波形并调用该工具，等待真实答复。正式确认使用工具在用户同意后返回的续跑参数；用户要求修改时更新规格重新评审。命令执行许可与用户批准规格分别处理。

用户要求查看原理图或实时跟踪设计时，使用[原理图技能](../readable-verilog-schematic/SKILL.md)。工程根确定后即可运行 `schematic --work-dir <工程根> --top <设计顶层>`，无需等 RTL 写完。交付本机地址，同一工程复用服务。按正常流程调度，阶段进度来自 last-run.json。预览和保存布局不改 RTL。用户显式保存后，工作台写回参数、内部信号、注释、逻辑块、完整 RTL 文件或经预览的复位配置，并记录修订。

**保护用户修改。** 工程工作台已启用或存在修订记录时，每次写 RTL 前后执行 `dispatch --brief --work-dir <工程根> --check-edits`。普通调度也检查修订。遇到 `review_user_edits` 先停写，逐条给出结论、理由、影响和适用的建议、疑问。遇到 `await_edit_reply` 等待用户回复。审阅时按[修订交接](../readable-verilog-schematic/references/interaction.md#修订交接)核对实际文件，保留用户修改。审阅回执不能替代规格批准或验证。

### 先判定任务，再进入阶段

普通 CLI 展示 Markdown 后，由用户在本机确认窗口核对 revision（无图形界面时保持待确认）。拒绝、关闭或无法交互时停在规格阶段。用户指定保留的 model_cases、示例及波形原样保留。模型失配先查模型、激励驱动和采样拍；需要改示例时先说明原值、新值、原因，取得用户授权再编辑草稿，并重新送审。已有批准示例发生变化时同时展示 model-cases.diff。

环境或仿真受阻仍按用户指定路径交付 Markdown。结论写在开头，列实际失败命令与诊断，缺少波形时明确哪些拍号与信号待验证。已有修改附真实带行号的 unified diff；已有失配用表列拍号、信号、期望和实际。可向 verify、dispatch 或环境安装器传 `--blocked-markdown <回应.md>`，保留工具记录，再补齐题面要求的分析。

规格将确认结果写入 `implementation_target.vendor`，从工程补足已知的 `family` 和 `part`。实现、审查、验证、故障定位或优化步骤需要厂商 EDA 时，把已确认的厂商、工程和本步操作交给 [FPGA 子技能](../readable-verilog-fpga/SKILL.md)。它按本地目录选定具体技能，将结果交回当前主责；涉及原语时沿用 `fpga_reference` 核对器件资源。

先根据用户要求的交付结果选择 `--task-type`。首次 dispatch 会在指定工作目录创建目录或调度记录，执行命令前同轮装载[工作区技能](../readable-verilog-workspace/SKILL.md)。有源码的新功能也可能属于 design。直接调用和宿主提供的 `first_dispatch` 都传入判定结果；操作已有 RTL 时按工程实际编译顺序重复传 `--source`，需要时追加 `-I`、`--testbench` 和 `--top`。

| 用户目标 | 类型 | 执行顺序与交付 |
|---|---|---|
| 按需求写新 RTL 或实现新功能 | `design` | 走下表的规格确认、模型、RTL、静态审查、验证与手册流程。 |
| 解释或修复已有 RTL 的编译错误、波形异常或功能偏差 | `debug` | 读取 `next_action.source_spec` 中的源码现状，同轮核对[规格](../readable-verilog-spec/SKILL.md)与[debug](../readable-verilog-debug/SKILL.md)。对照需求和失败证据定位根因。仅定位时交付证据，要求修复时用同一用例复验。 |
| 在保持功能的前提下缩短已有代码，或改善面积、时序、功耗等指标 | `optimize` | 固定原版源码、接口、约束和指标，取得同口径基线，再在候选副本上优化。按目标选用专项，逐拍或形式等价验证后复测指标。 |

debug 和 optimize 在原工程布局中工作，交给当前宿主按 `next_action.steps` 逐步完成。先看已有工程文件清单定位源码，只有源码或目标确实无法确定时再询问。用户同时要求修错和优化时先恢复正确行为，再以修复版为优化基线。

### 新设计流程

验证通过后按[手册主线](../readable-verilog-manual/references/design-manual.md)独立编写工程的 `docs/manual.md`。逐文件说明只用于单独交付和源码维护。总册不按文件拼接。

模型通过后、进入 RTL 前，`await_precision_choice` 必须由总调度提问是否需要精度和量化位宽搜索。只在用户明确选择搜索后执行 `argv_yes` 并按返回动作装载[精度分析](../readable-verilog-precision/SKILL.md)。拒绝执行 `argv_no`，未答复等待。精度问答不调用规格批准工具。展示分析报告后，保留原方案用 `argv_keep`，改变位宽或数值行为用 `argv_revise` 退回规格重新确认。

总调度器 `readable-verilog-generator` 按下表交接；点击主责名进入该技能。自动执行的阶段直接使用 dispatch 已生成的证据。

| 顺序 | 主责技能 | 协作时机、分工与交接 |
|---|---|---|
| **0. 调度器入口** | **`readable-verilog-generator`（本技能）** | FPGA 任务先确认厂商，再登记目标并运行 dispatch，按 next_skill 进入当前阶段；每步交回证据后再由本入口调度。 |
| 1. 工作区与源清单 | [readable-verilog-workspace](../readable-verilog-workspace/SKILL.md) | 建目录并确定 RTL、IP、TB 的实际清单。后续任何阶段在工作目录创建或移动文件前，同轮装载 workspace 核对路径；新建仿真、综合和实现工程放在 `prj/`。 |
| 2. 确认规格 | [readable-verilog-spec](../readable-verilog-spec/SKILL.md) | 确定协议时由 [bus](../readable-verilog-bus/SKILL.md) 给端点、位宽和握手；FPGA 规格由 [fpga](../readable-verilog-fpga/SKILL.md) 提供确认的目标、工具流程及适用的器件约束。已有逐拍示例时 model 只读检查可判定性，spec 汇总后请用户确认。 |
| 3. 冻结 golden | [readable-verilog-model](../readable-verilog-model/SKILL.md) | 用确认版 spec 运行独立模型。遇到两种合理结果时，把输入、拍号和冲突输出退给 spec；重新确认后再冻结 golden。 |
| 4. 实现或修复 RTL | [readable-verilog-rtl-implement](../readable-verilog-rtl-implement/SKILL.md) / [readable-verilog-edit](../readable-verilog-edit/SKILL.md) | rtl-implement 和 edit 动笔前同轮装载[代码压缩](../readable-verilog-compact/SKILL.md)。涉及展开、函数或任务时，同批装载对应的 [`generate` 展开块](../readable-verilog-generate-block/SKILL.md)、[function](../readable-verilog-function/SKILL.md) 或 [task](../readable-verilog-task/SKILL.md)。接口与 golden 已定后，rtl-implement 按[状态机](../readable-verilog-fsm/SKILL.md)和[always 块](../readable-verilog-always/SKILL.md)落实转移、寄存和输出时序，同时 verify 按 spec 准备独立 TB。随代码写实英中模块头、区域标题、端口尾注和各组、各块的职责说明。修复时 edit 改 RTL，verify 保留原失败激励；两者不同时改同一文件。 |
| 5. 排版 | [readable-verilog-format](../readable-verilog-format/SKILL.md) | format 出 diff。遇到 [`generate` 展开块](../readable-verilog-generate-block/SKILL.md) 保持 `begin:标签` 同行，[function](../readable-verilog-function/SKILL.md) 和 [task](../readable-verilog-task/SKILL.md) 保持声明头完整。区域归属有疑义时 review 可同时只读分析。确认写回后交第 6 步。 |
| 6. 静态审查 | [readable-verilog-review](../readable-verilog-review/SKILL.md) | 对最终源清单审查驱动、位宽与层次连接，按两个专项核对状态恢复和每块的写入目标，并核对确认版接口；按实际构造用 [`generate` 展开块](../readable-verilog-generate-block/SKILL.md) 核对副本驱动、[function](../readable-verilog-function/SKILL.md) 核对返回覆盖、[task](../readable-verilog-task/SKILL.md) 核对写回时刻。硬件长路径从寄存器输入跨 `wire/assign` 追踪；自动对齐已有区域标题与信号尾注，含 `--keep-layout`。缺头、区域或用途说明退回 edit。时序块写多个寄存器时，按 [always](../readable-verilog-always/SKILL.md) 建议决定是否拆分。通过后交 verify。 |
| 7. 编译与对拍 | [readable-verilog-verify](../readable-verilog-verify/SKILL.md) | 按回执在 `tb/tb_<DUT>.v` 编写自检台，同轮装载代码分类与压缩技能。仿真前验收 TB 注释，按回执的成功与失败标记自检，并逐拍对齐 golden。涉及 [`generate` 展开块](../readable-verilog-generate-block/SKILL.md)、[function](../readable-verilog-function/SKILL.md) 或 [task](../readable-verilog-task/SKILL.md) 时，同轮核对展开实例、返回值或等待与写回时刻。model 提供同版 golden 与采样约定，verify 独立驱动对端并比较真实轨迹，交付验证报告。有覆盖资料或用户要求分析时，verify 对照 RTL、激励与实测记录核查统计范围、真实性和缺口，交回依据与补测建议。分别判断仿真通过和覆盖目标达成。 |
| 8. 出版两册 | [readable-verilog-manual](../readable-verilog-manual/SKILL.md) | 验证通过后，manual 盘点现有资料。spec 提供确认版条款和波形，verify 提供测试台、仿真结果和覆盖率核查结论，fpga 协助核对已有综合、实现、资源和时序报告。出现异常、来源冲突或行为不符时退回对应技能核查。保留原数与依据，核实后写入总册，不为补文档重跑。workspace 对齐最终源清单；manual 出版两册并交回执。关键时序对照最终 RTL 与实测轨迹，Windows 默认用 Word，Linux 用 Shell 入口调用 Pandoc 和 LibreOffice Writer。DOC 和 PDF 须内嵌波形、保留表格边框；后端不可用时报告原因。 |
| 退回分支（任一阶段失败） | [readable-verilog-debug](../readable-verilog-debug/SKILL.md) | 首次分歧或工具错误出现时，verify 提供失败拍/日志，review 反查驱动与父实例；debug 判定责任，转 edit、verify、model 或 spec 后复验。 |

**同阶段装载。** 先读 `next_action`。有 `required_entries` 时，动笔前必须将其中所有入口装载到本轮上下文；相对路径从总技能目录解析。本轮只读工作转为创建或移动文件时，先装载 `required_if_creating_or_moving_files` 指定的入口，再执行文件操作。按当前规格、源码或诊断判断 `active_skills[].when`，同轮读取主责和本步确实用到的协作入口。已读且未变的正文直接复用。按 `task` 写当前产物；后续阶段到达时再加载。

例如，生成三段式状态机时，同轮读取 rtl-implement、fsm 和 always：rtl-implement 写 RTL，fsm 确定寄存、转移及输出分工，always 核对每个时序块的写入目标。普通寄存器流水线读取 rtl-implement 和 always；规格或 RTL 出现状态机时再加入 fsm。已选协议或器件的专项按各自条件叠加。

- **新模块设计**默认交付确认版 spec、RTL、验证结果，以及基于最终源码的设计手册。根据本次交付从需求和已有工程填写模块行为与验收条件。器件型号影响结果时再细化；注释语言沿用已知偏好或默认中文。正文与区域标题遵从选择，各模块保留英中双语头。
- **专项任务**直接调用对应技能。仅排版、审查、注释或局部修复，按用户范围做最小验收。功能命名、接口和代码位置见[接口与模块布局](../readable-verilog-rtl-implement/references/interface-standard.md)。
- **协作**由 workspace 跟踪文件归属，bus 核对协议端点和位宽，fpga 负责厂商确认、EDA 技能选择和器件资源核对。ASIC 宏绑定以工艺库为准；纯仿真按约定时标验收。

## 执行与续跑

**DSH 的两次答复各有用途。** 范围问答显示 `tool: verilog_confirm_spec` 时，直接调用该工具收集规格问题的答复；用返回的 `next_action` 起草并续跑。通用提问工具不能为该批问题出具回执。正式审阅仍先发送当前 Markdown，再通过同一工具请求批准该版本。只在调度到 model/verify 后准备逐拍模型或 TB。

**代码分类。** 生成和编辑 RTL 前，同轮装载[代码分类](../readable-verilog-classify/SKILL.md)。排版和人工审查涉及分组时复用该技能。新设计出现 `document_always` 时，按 `missing_comments` 的路径和行号为自维护 RTL 的每个缺注释块补上用途，复核功能分组后续跑。出现 `document_blocks` 时按同一清单修正模块头、区域、端口尾注、声明与赋值组或块说明。

**流水化子技能的装载时机。** 宿主按下表在对应阶段同轮读取[组合长路径流水化](../readable-verilog-pipeline/SKILL.md)。新设计从 `active_skills` 取条件和入口；已有 RTL 优化从 `next_action.steps[].support` 取当前步骤的条件和入口。

| 路线与主责 | 何时装载、做什么 |
|---|---|
| 新设计 · rtl-implement（`write_rtl`） | 编写可综合 RTL 前按 `required_entries` 同轮装载，先核对寄存边界、动态选路与循环依赖；按允许的拍数布置各级寄存器，对齐数据、有效位与控制信号。 |
| 已有 RTL 优化 · review | 评估长链是否需要打拍时装载；定位路径起止点，核对原版延迟、吞吐、停顿协议和时序基线。 |
| 已有 RTL 优化 · edit | 实施打拍时装载；切分算术链、循环依赖或分支选择器，保留优先级、反馈关系及事务顺序。 |
| 已有 RTL 优化 · verify | 验证流水化候选时装载；按批准的拍差或握手事务对照原版，并用同一约束复测关键路径。 |

若切分会超出已确认的输出延迟，先交 spec 确认，再进入实现。默认审查返回 `repair_comb_path` 时，edit 与流水化专项同轮按 `paths` 修订。仅化简控制分支或比较表达式的任务分别使用[分支化简](../readable-verilog-branch-simplify/SKILL.md)或[比较判断优化](../readable-verilog-compare-optimize/SKILL.md)。

1. **定位环境。** 复用已知解释器。DSH 首次调用 `verilog_runtime`，以返回的 workspace 为工作目录。若有 first_dispatch，填写任务类型和目标，按需追加已有 RTL 源清单后执行；否则运行 runtime_lookup，成功时使用实际解释器，缺少环境时按 setup 提示配置。遇到访问拒绝先处理所报路径的权限。独立安装用总技能的 `scripts/setup_environment.py --check`。[运行时说明](references/runtime.md)
2. **登记目标。** 宿主提供 `get_goal` 时核对会话目标；没有原生 Goal 工具时直接用 dispatch 记录工程目标。用户要求联动且宿主允许时创建或复用同一 Goal；冲突或暂停交用户裁决。[宿主调用约定](references/host-goal.md)
3. **启动调度。** Codex 使用开头的首次调度命令。已执行 first_dispatch 时直接使用其结果。design 默认包含两册；仅用户明确省略最终文档时传 `--design-only`，仍需确认 spec。已知接口可重复传 `--protocol`。规格、生成和编辑阶段也会从目标中的协议名获取参考页；同轮装载 bus 后先核实端点，再按协议前缀确定端口名。`required_if_defining_bus_ports` 适用于稍后才识别出的接口。
4. **推进当前阶段。** LLM 依据本次需求和已有资料选题。能确定的值直接写入草稿；可选事项用 `--spec-question "题干" "方案一" "方案二"`，需要用户给出路径等开放值时用 `--spec-input`。题目已知可随首次 dispatch 一并传入。DSH 遇到 ask_user 直接调用指定工具，把用户点选或自填的答案写入草稿；有未答项只补问该项。按 resume_after_work 提交讨论稿，到 await_confirmation 向用户展示每份当前 Markdown 与波形，等待对本版的明确批准。
5. **退回或完成。** 模型揭示歧义交 spec 修订并重新确认；编译或对拍失败交 debug 后复验。`write_manuals`、`export_manuals` 交 manual。完成时从 next_action.evidence 读取交付文件路径，核对所列文件并汇报结果。[状态与退回条件](references/dispatch.md)

---
name: readable-verilog-generator
description: Route RTL requests before starting work. Use for new designs, debugging existing RTL from source and failure evidence, or optimizing existing RTL against a baseline. Coordinate the host Goal and verified delivery.
---

# RTL 设计调度器

## 交付与调用顺序

DSH 首次读取 `verilog_runtime` 的版本与构建指纹。环境准备后使用其 `dispatch_args`（暖环境直接用 `first_dispatch`），保留 `--dsh-session`。遇到带 `tool: verilog_confirm_spec` 的 ask_user，向用户展示具体条款及波形并调用该工具，等待真实答复。正式确认使用工具在用户同意后返回的续跑参数；用户要求修改时更新规格重新评审。命令执行许可与用户批准规格分别处理。

### 先判定任务，再进入阶段

先根据用户要求的交付结果选择 `--task-type`。首次 dispatch 会在指定工作目录创建目录或调度记录，执行命令前同轮装载[工作区技能](../readable-verilog-workspace/SKILL.md)。有源码的新功能也可能属于 design。直接调用和宿主提供的 `first_dispatch` 都传入判定结果；操作已有 RTL 时按工程实际编译顺序重复传 `--source`，需要时追加 `-I`、`--testbench` 和 `--top`。

| 用户目标 | 类型 | 执行顺序与交付 |
|---|---|---|
| 按需求写新 RTL 或实现新功能 | `design` | 走下表的规格确认、模型、RTL、静态审查、验证与手册流程。 |
| 解释或修复已有 RTL 的编译错误、波形异常或功能偏差 | `debug` | 读取 `next_action.source_spec` 中的源码现状，同轮核对[规格](../readable-verilog-spec/SKILL.md)与[debug](../readable-verilog-debug/SKILL.md)。对照需求和失败证据定位根因。仅定位时交付证据，要求修复时用同一用例复验。 |
| 在保持功能的前提下缩短已有代码，或改善面积、时序、功耗等指标 | `optimize` | 固定原版源码、接口、约束和指标，取得同口径基线，再在候选副本上优化。按目标选用专项，逐拍或形式等价验证后复测指标。 |

debug 和 optimize 在原工程布局中工作，交给当前宿主按 `next_action.steps` 逐步完成。先看已有工程文件清单定位源码，只有源码或目标确实无法确定时再询问。用户同时要求修错和优化时先恢复正确行为，再以修复版为优化基线。

### 新设计流程

总调度器 `readable-verilog-generator` 按下表交接；点击主责名进入该技能。自动执行的阶段直接使用 dispatch 已生成的证据。

| 顺序 | 主责技能 | 协作时机、分工与交接 |
|---|---|---|
| **0. 调度器入口** | **`readable-verilog-generator`（本技能）** | 首次调用先登记目标并运行 dispatch，按 next_skill 进入当前阶段；每步交回证据后再由本入口调度。 |
| 1. 工作区与源清单 | [readable-verilog-workspace](../readable-verilog-workspace/SKILL.md) | 建目录并确定 RTL、IP、TB 的实际清单。后续任何阶段在工作目录创建或移动文件前，同轮装载 workspace 核对路径；新建仿真、综合和实现工程放在 `prj/`。 |
| 2. 确认规格 | [readable-verilog-spec](../readable-verilog-spec/SKILL.md) | 确定协议时由 [bus](../readable-verilog-bus/SKILL.md) 给端点、位宽和握手；涉及 FPGA 原语时由 [fpga](../readable-verilog-fpga/SKILL.md) 给器件约束。已有逐拍示例时 model 只读检查可判定性，spec 汇总后请用户确认。 |
| 3. 冻结 golden | [readable-verilog-model](../readable-verilog-model/SKILL.md) | 用确认版 spec 运行独立模型。遇到两种合理结果时，把输入、拍号和冲突输出退给 spec；重新确认后再冻结 golden。 |
| 4. 实现或修复 RTL | [readable-verilog-generate](../readable-verilog-generate/SKILL.md) / [readable-verilog-edit](../readable-verilog-edit/SKILL.md) | generate 和 edit 动笔前同轮装载[代码压缩](../readable-verilog-compact/SKILL.md)。接口与 golden 已定后，generate 按[状态机](../readable-verilog-fsm/SKILL.md)和[always 块](../readable-verilog-always/SKILL.md)落实转移、寄存和输出时序，同时 verify 按 spec 准备独立 TB。修复时 edit 改 RTL，verify 保留原失败激励；两者不同时改同一文件。 |
| 5. 排版 | [readable-verilog-format](../readable-verilog-format/SKILL.md) | format 出 diff；区域归属有疑义时 review 可同时只读分析。确认写回后交第 6 步。 |
| 6. 静态审查 | [readable-verilog-review](../readable-verilog-review/SKILL.md) | 对最终源清单审查驱动、位宽与层次连接，按两个专项核对状态恢复和每块的写入目标，并核对确认版接口；通过后交 verify。 |
| 7. 编译与对拍 | [readable-verilog-verify](../readable-verilog-verify/SKILL.md) | 撰写 Verilog TB 时同轮装载代码压缩技能。model 提供同版 golden 与采样约定，verify 独立驱动对端并比较真实轨迹，交付验证报告。 |
| 8. 出版两册 | [readable-verilog-manual](../readable-verilog-manual/SKILL.md) | 验证通过后，spec 提供确认版条款和波形，verify 提供报告，workspace 对齐最终源清单；manual 出版两册并交回执。 |
| 退回分支（任一阶段失败） | [readable-verilog-debug](../readable-verilog-debug/SKILL.md) | 首次分歧或工具错误出现时，verify 提供失败拍/日志，review 反查驱动与父实例；debug 判定责任，转 edit、verify、model 或 spec 后复验。 |

**同阶段装载。** 先读 `next_action`。有 `required_entries` 时，动笔前必须将其中所有入口装载到本轮上下文；相对路径从总技能目录解析。本轮只读工作转为创建或移动文件时，先装载 `required_if_creating_or_moving_files` 指定的入口，再执行文件操作。按当前规格、源码或诊断判断 `active_skills[].when`，同轮读取主责和本步确实用到的协作入口。已读且未变的正文直接复用。按 `task` 写当前产物；后续阶段到达时再加载。

例如，生成三段式状态机时，同轮读取 generate、fsm 和 always：generate 写 RTL，fsm 确定寄存、转移及输出分工，always 核对每个时序块的写入目标。普通寄存器流水线读取 generate 和 always；规格或 RTL 出现状态机时再加入 fsm。已选协议或器件的专项按各自条件叠加。

- **新模块设计**默认交付确认版 spec、RTL、验证结果，以及基于最终源码的设计手册。根据本次交付从需求和已有工程填写模块行为与验收条件。目标平台影响结果时才讨论；注释语言沿用已知偏好或默认中文。正文与区域标题遵从选择，各模块保留英中双语头。
- **专项任务**直接调用对应技能。仅排版、审查、注释或局部修复，按用户范围做最小验收。功能命名、接口和代码位置见[接口与模块布局](../readable-verilog-generate/references/interface-standard.md)。
- **协作**由 workspace 跟踪文件归属，bus 核对协议端点和位宽，fpga 核对器件资源。ASIC 宏绑定以工艺库为准；纯仿真按约定时标验收。

## 执行与续跑

已有 RTL 在 optimize 路线确定基线后，按目标调用[分支化简](../readable-verilog-branch-simplify/SKILL.md)或[比较判断优化](../readable-verilog-compare-optimize/SKILL.md)。同时涉及两者时，先确定各分支的优先级与生效范围，再化简其中的判断，最后对整块复验。

1. **定位环境。** 复用已知解释器。DSH 首次调用 `verilog_runtime`，以返回的 workspace 为工作目录。若有 first_dispatch，填写任务类型和目标，按需追加已有 RTL 源清单后执行；否则运行 runtime_lookup，成功时使用实际解释器，缺少环境时按 setup 提示配置。遇到访问拒绝先处理所报路径的权限。独立安装用总技能的 `scripts/setup_environment.py --check`。[运行时说明](references/runtime.md)
2. **登记目标。** 宿主提供 `get_goal` 时核对会话目标；没有原生 Goal 工具时直接用 dispatch 记录工程目标。用户要求联动且宿主允许时创建或复用同一 Goal；冲突或暂停交用户裁决。[宿主调用约定](references/host-goal.md)
3. **启动调度。** 从工程根运行 `python -m verilog_generator dispatch --brief --work-dir <工程> --task-type <design|debug|optimize> --goal "<交付目标和验收条件>"`。已执行 first_dispatch 时直接使用其结果。design 默认包含两册；仅用户明确省略最终文档时传 `--design-only`，仍需确认 spec。已知接口可重复传 `--protocol`。规格、生成和编辑阶段也会从目标中的协议名获取参考页；同轮装载 bus 后先核实端点，再按协议前缀确定端口名。`required_if_defining_bus_ports` 适用于稍后才识别出的接口。
4. **推进当前阶段。** 收到 `wait_for_user_reply: true` 时，在原对话向用户提出 `question` 并停下等待。新设计有目标时，先执行 `select_spec_questions`：读规格技能的确认事项表，从当前需求和工程资料选题。把每条具体问题用一个 `--spec-question` 交回 dispatch；在当前对话展示返回的完整问题列表，再请用户确认范围。若无未决项，用已知输入和预期输出提一条具体验收确认题。得到相关答复后进入 `after_user_reply`，把答案写入草稿并按 `--spec-answered` 续跑。 由当前 LLM 判断本次交付涉及哪些事项，按已知需求填 argv_template；只对会改变设计或验收的未定事项追加问题。范围核对和整版确认均须取得用户回复。工具选择只展示本次需要决定的类别。选外部软件后，把用户填写或确认的安装目录或可执行文件路径写入对应位置字段，再续跑。按 path 修改草稿后执行 resume_after_work。到 await_confirmation，按 spec 的确认事项表展示本模块的约定、验收示例和波形；适用的总线、并行、状态、缓冲等设计决定一并列出。在当前对话展示本版并停下；只有用户随后明确同意该版本，才执行 argv_after_approval。模型、RTL、TB 依次消费该版规格。退出 1 时按 status 继续。摘要不足时按 report_path 查具体证据；公开入口与实测矛盾时再查工具实现。
5. **退回或完成。** 模型揭示歧义交 spec 修订并重新确认；编译或对拍失败交 debug 后复验。`write_manuals`、`export_manuals` 交 manual。完成时从 next_action.evidence 读取交付文件路径，核对所列文件并汇报结果。[状态与退回条件](references/dispatch.md)

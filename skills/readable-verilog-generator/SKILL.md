---
name: readable-verilog-generator
description: Own end-to-end RTL design requests. Set the delivery objective, coordinate the host Goal, require an approved specification before implementation and deliver verified RTL and its design manual by default, and resume or replan from evidence.
---

# RTL 设计调度器

## 交付与调用顺序

总调度器 `readable-verilog-generator` 按下表交接；点击主责名进入该技能。自动执行的阶段直接使用 dispatch 已生成的证据。

| 顺序 | 主责技能 | 协作时机、分工与交接 |
|---|---|---|
| **0. 调度器入口** | **`readable-verilog-generator`（本技能）** | 首次调用先登记目标并运行 dispatch，按 next_skill 进入当前阶段；每步交回证据后再由本入口调度。 |
| 1. 工作区与源清单 | [readable-verilog-workspace](../readable-verilog-workspace/SKILL.md) | 建目录并确定 RTL、IP、TB 的实际清单。后续各阶段有文件定位问题时再由 workspace 核对路径和版本。 |
| 2. 确认规格 | [readable-verilog-spec](../readable-verilog-spec/SKILL.md) | 确定协议时由 [bus](../readable-verilog-bus/SKILL.md) 给端点、位宽和握手；涉及 FPGA 原语时由 [fpga](../readable-verilog-fpga/SKILL.md) 给器件约束。已有逐拍示例时 model 只读检查可判定性，spec 汇总后请用户确认。 |
| 3. 冻结 golden | [readable-verilog-model](../readable-verilog-model/SKILL.md) | 用确认版 spec 运行独立模型。遇到两种合理结果时，把输入、拍号和冲突输出退给 spec；重新确认后再冻结 golden。 |
| 4. 实现或修复 RTL | [readable-verilog-generate](../readable-verilog-generate/SKILL.md) / [readable-verilog-edit](../readable-verilog-edit/SKILL.md) | 接口与 golden 已定后，generate 写 RTL，同时 verify 按 spec 准备独立 TB。修复时 edit 改 RTL，verify 保留原失败激励；两者不同时改同一文件。 |
| 5. 排版 | [readable-verilog-format](../readable-verilog-format/SKILL.md) | format 出 diff；区域归属有疑义时 review 可同时只读分析。确认写回后交第 6 步。 |
| 6. 静态审查 | [readable-verilog-review](../readable-verilog-review/SKILL.md) | 对最终源清单审查驱动、位宽与层次连接，并核对确认版接口；通过后交 verify。 |
| 7. 编译与对拍 | [readable-verilog-verify](../readable-verilog-verify/SKILL.md) | model 提供同版 golden 与采样约定，verify 独立驱动对端并比较真实轨迹，交付验证报告。 |
| 8. 出版两册 | [readable-verilog-manual](../readable-verilog-manual/SKILL.md) | 验证通过后，spec 提供确认版条款和波形，verify 提供报告，workspace 对齐最终源清单；manual 出版两册并交回执。 |
| 退回分支（任一阶段失败） | [readable-verilog-debug](../readable-verilog-debug/SKILL.md) | 首次分歧或工具错误出现时，verify 提供失败拍/日志，review 反查驱动与父实例；debug 判定责任，转 edit、verify、model 或 spec 后复验。 |

`active_skills` 中 lead 负责合并结论和写入本轮产物；support 在 `when` 成立时按 `task` 提供证据给 `handoff_to`。子技能入口中的链接按触发条件使用：主责完成本轮产物后重跑 dispatch；协作项把证据交回当前主责。独立专项在用户要求的产物验收后结束。

- **新模块设计**默认交付确认版 spec、RTL、验证结果，以及基于最终源码的设计手册。首轮合并讨论模块行为、验收条件、目标平台（FPGA / ASIC / 纯仿真）和注释语言（Chinese 默认、English 或自定义）。正文与区域标题遵从选择，各模块保留英中双语头。
- **专项任务**直接调用对应技能。仅排版、审查、注释或局部修复，按用户范围做最小验收。功能命名、接口和代码位置见[接口与模块布局](../readable-verilog-generate/references/interface-standard.md)。
- **协作**由 workspace 跟踪文件归属，bus 核对协议端点和位宽，fpga 核对器件资源。ASIC 宏绑定以工艺库为准；纯仿真按约定时标验收。

## 执行与续跑

1. **定位环境。** 复用已知解释器。DSH 可调用一次 `verilog_runtime`；独立安装从主技能目录运行一次 `python -B scripts/setup_environment.py --check`。参数用子命令 `--help` 查询。环境故障用 `python -B scripts/check_environment.py`；仅在命令缺失、报错或结果与文档矛盾时追查工具实现。[运行时说明](references/runtime.md)
2. **登记目标。** 宿主提供 `get_goal` 时核对会话目标；没有原生 Goal 工具时直接用 dispatch 记录工程目标。用户要求联动且宿主允许时创建或复用同一 Goal；冲突或暂停交用户裁决。[宿主调用约定](references/host-goal.md)
3. **启动调度。** 运行 `python -m verilog_generator dispatch --work-dir <工程> --goal "<交付目标和验收条件>"`。默认包含两册；仅用户明确省略最终文档时传 `--design-only`，仍需确认 spec。用 `--with-manuals` 恢复完整范围；已知接口可重复传 `--protocol`。
4. **推进当前阶段。** 优先执行 stdout 的 `next_action`；按已知需求替换 argv_template 占位符，仅对未定字段提问。用 `status`、`next_skill`、`question/problem`、`documents` 核实交接，说明当前主责和下一项产物。退出 1 通常表示待推进。按需调用 `active_skills`；字段查 `init-spec`，接口查 `bus --protocol <协议>`，完整轨迹查 `report_path`。取得新证据或用户决定后再次 dispatch。
5. **退回或完成。** 模型揭示歧义交 spec 修订并重新确认；编译或对拍失败交 debug，修正 RTL、TB、模型或规格后复验。`write_manuals`、`export_manuals` 继续交 manual。默认核实规格书、逐源码设计手册和 `reports/delivery.json` 后完成宿主 Goal。[状态与退回条件](references/dispatch.md)

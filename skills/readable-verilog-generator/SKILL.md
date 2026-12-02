---
name: readable-verilog-generator
description: Own end-to-end RTL design requests. Set the delivery objective, coordinate the host Goal, require an approved specification before implementation and deliver verified RTL and its design manual by default, and resume or replan from evidence.
---

# RTL 设计调度器

## 交付与调用顺序

`generator → workspace → spec（用户确认）→ model（golden）→ generate / edit → format → review → verify → manual`

- **新模块设计**默认交付确认版 spec、RTL、验证结果，以及基于最终源码的设计手册。首轮合并讨论模块行为、验收条件、目标平台（FPGA / ASIC / 纯仿真）和注释语言（Chinese 默认、English 或自定义）。正文与区域标题遵从选择，各模块保留英中双语头。
- **专项任务**直接调用对应技能。仅排版、审查、注释或局部修复，按用户范围做最小验收。功能命名、接口和代码位置见[接口与模块布局](../readable-verilog-generate/references/interface-standard.md)。
- **协作**由 workspace 跟踪文件归属，bus 核对协议端点和位宽，fpga 核对器件资源。ASIC 宏绑定以工艺库为准；纯仿真按约定时标验收。

## 执行与续跑

1. **定位环境。** 复用已知解释器。DSH 可调用一次 `verilog_runtime`；独立安装从主技能目录运行一次 `python -B scripts/setup_environment.py --check`。参数用子命令 `--help` 查询。环境故障用 `python -B scripts/check_environment.py`；仅在命令缺失、报错或结果与文档矛盾时追查工具实现。[运行时说明](references/runtime.md)
2. **登记目标。** 用原生 `get_goal` 核对会话目标。用户要求联动且宿主允许时创建或复用同一 Goal；冲突或暂停交用户裁决。[宿主调用约定](references/host-goal.md)
3. **启动调度。** 运行 `python -m verilog_generator dispatch --work-dir <工程> --goal "<交付目标和验收条件>"`。默认包含两册；仅用户明确省略最终文档时传 `--design-only`，仍需确认 spec。用 `--with-manuals` 恢复完整范围；已知接口可重复传 `--protocol`。
4. **推进当前阶段。** 从 stdout 读取 `status`、`next_skill`、`question/problem`、`documents`，说明当前主责和下一项产物。退出 1 通常表示待推进。按需调用 `active_skills`；字段查 `init-spec`，接口查 `bus --protocol <协议>`，完整轨迹查 `report_path`。取得新证据或用户决定后再次 dispatch。
5. **退回或完成。** 模型揭示歧义交 spec 修订并重新确认；编译或对拍失败交 debug，修正 RTL、TB、模型或规格后复验。`write_manuals`、`export_manuals` 继续交 manual。默认核实规格书、逐源码设计手册和 `reports/delivery.json` 后完成宿主 Goal。[状态与退回条件](references/dispatch.md)

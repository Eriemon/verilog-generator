---
name: readable-verilog-generator
description: Own end-to-end RTL design requests. Set the delivery objective, coordinate the host Goal, schedule spec, model, RTL, verification and requested manuals, and resume or replan from evidence.
---

# RTL 设计调度器

## 完整设计的第一步

已知套件解释器时直接执行下方 dispatch。DSH 提供 `verilog_runtime` 时可用它一次定位生效的技能与解释器；独立安装从当前技能根运行 `python -B scripts/setup_environment.py --check` 一次即可。成功后复用返回路径。把平台、语言和影响接口的未定项合并到首次规格讨论。

dispatch 退出 1 通常表示还有阶段要做。直接从 stdout 取 status、next_skill、question/problem 和 documents；只有需要完整轨迹时再打开 report_path。以本轮输出选主责技能；只载入当前阶段需要的参考。用 `init-spec` 取得规格字段，用 `bus --protocol <协议>` 取得具体接口页。只有命令缺失、报错或输出与文档矛盾时才定向检查相应工具；普通设计不递归枚举技能目录、site-packages 或逐个读取后续阶段的实现。

## 预期调用顺序

`generator → workspace → spec（用户确认）→ model（golden）→ generate / edit → format → review → verify → manual（需要手册时）`

- **首轮**：从需求提取模块、可见行为和验收条件。一起确认交付范围、目标平台（FPGA / ASIC / 纯仿真）及代码注释语言：**中文（Chinese，默认） / English / 自定义**。已有明确选择直接记入规格。语言适用于 RTL、testbench 的正文及区域标题；每个模块独立保留英文在前、中文在后的双语头。
- **协作**：workspace 跟踪各阶段文件归属；涉及总线时 bus 核对端点、协议与位宽；面向 FPGA 时 fpga 核对目标族、原语或 IP。ASIC 工艺宏按实际库绑定，纯仿真按约定时标验收。
- **退回**：模型暴露规格歧义 → spec 修订、展示并重新确认；编译或对拍失败 → debug 定位 → 修正 RTL、TB、模型或规格 → 重跑受影响阶段。

## 执行与续跑

1. 读取会话原生 `get_goal`。用户要求联动且宿主允许时，创建或复用同一 Goal；暂停或冲突由用户裁决。[宿主调用约定](references/host-goal.md)
2. 用套件解释器执行 `python -m verilog_generator dispatch --work-dir <工程> --goal "<交付目标和验收条件>"`。仅需设计与验证加 `--design-only`；需要正式出版加 `--with-manuals`。已知协议可重复传 `--protocol`。
3. 向用户说明当前阶段、主责和下一项产物。按 `next_skill` 执行，需要协作时查 `active_skills`。拿到新证据或用户决定后再次 dispatch。达到 `plan.terminal_status` 并核实产物后，同步宿主 Goal。[状态与退回条件](references/dispatch.md)

仅排版、静态审查、注释或明确的小改，按用户目标直接调用对应专项并做最小验收。按功能命名，审查以真实驱动、消费端和采样时刻为依据。接口、双语头及功能分区见[接口与模块布局](../readable-verilog-generate/references/interface-standard.md)。

本会话复用已确定的解释器；命令选项查子命令 `--help`。安装与环境诊断在总技能目录运行一次 `python -B scripts/check_environment.py`。[运行时说明](references/runtime.md)

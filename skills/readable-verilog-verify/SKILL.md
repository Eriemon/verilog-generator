---
name: readable-verilog-verify
description: Use when compiling Verilog-2001, running a self-checking testbench, or diagnosing the first compile, elaboration or simulation failure from tool output.
---

# 编译与自检仿真

首个失败周期或报错行已确定后，要定位 DUT 及父层原因时，交[故障定位](../readable-verilog-debug/SKILL.md)并提供顶层、源清单、对应实例信号和原始日志。

从本次设计规格导出激励与期望。明确复位后的首个有效采样、状态保持与更新条件、参数边界和输出延迟。存在多个时钟域时按各域的事件分别记账，用事务顺序对照两端结果。

新写 testbench 沿用工程 comment_language 写正文及区域标题，各模块保留英中双语头。激励块说明要触发的条件，采样块说明在哪个沿、哪个调度阶段读取，检查块说明期望值如何独立得出。超时和完成标记说明判定条件。协议名、信号名以及供脚本解析的日志标记保持原文。

根据改动选择反例：复位与使能同时有效、连续接收后停顿、空或满边界、最小/最大参数、符号边界、首次进位及非法状态恢复。载荷和有效位在同一约定采样点比较；需要检出未知值时用四态比较。testbench 设明确的超时和结束判据，把期望、实际、首个失败周期写入日志。硬件目标的仿真激励和延迟放在测试台。纯仿真 DUT 可以使用规格约定的延迟，TB 按对应时标观测；参数诊断按工程约定使用 `> INFO: [Verilog]`、`> WARNING: [Verilog]` 或 `> ERR: [Verilog]`。

确认设计顶层、testbench 顶层、源清单、include 目录、向量文件及工作目录。若输入是日志，先定位第一条编译/展开错误或第一个采样不一致；后续派生错误留作辅助。用户指定其他仿真器时，使用该工程已有运行入口并注明实际工具。

使用套件解释器在 testbench 能找到相对向量的目录运行。验证入口调用环境中的 `iverilog -g2001` 和 `vvp`。

```powershell
& $py -m verilog_generator verify @rtlFiles --top $designTop
& $py -m verilog_generator verify @rtlFiles $tbFile --top $tbTop --run --timeout 120 --pass-marker $passMarker --fail-marker $failMarker
```

有头文件时追加 `-I $includeDir`。新自检台在独立输出行首打印成功或失败标记，把这两个标记传给验证入口。检查 `self_check.pass_seen` 和 `fail_seen`；失败或超时须让最终调用者收到非零退出码。已有测试台使用其他判据时核对原判据。未提供标记时 `self_check` 为 null，`passed` 仅说明进程正常结束。

通过时给出顶层、实际检查的场景和自检证据。失败时给出首个错误文件/行或周期、激励、期望与实际；编译失败后仿真阶段标记未执行。需要把真实采样输出与独立 Python 模型逐值比对时走[完整流程](../readable-verilog-generate/references/full-workflow.md)。

**随包示例。** 发布包中的 `assets/examples/readme/axis_packet_meter.v` 可配合[示例自检台](examples/tb_axis_packet_meter.v)运行，顶层为 `tb_axis_packet_meter`。此自检台的通过条件是末尾出现 `METER_PASS checks=14` 且没有 `METER_FAIL`；其它设计使用各自的验证规格。


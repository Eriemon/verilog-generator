---
name: readable-verilog-verify
description: Use when compiling Verilog-2001, running a self-checking testbench, or diagnosing the first compile, elaboration or simulation failure from tool output.
metadata:
  version: "v1.1.0"
---

# 编译与自检仿真

## 准备自检台

测试台与 RTL 使用同一 `code_style`。按[排版规则](../readable-verilog-format/SKILL.md)处理端口、声明和被测实例，单比特显式写位宽，紧凑版为 `[0:0]`。

撰写 Verilog TB 前同轮读取[代码压缩](../readable-verilog-compact/SKILL.md)。任务调用或循环体可按单条语句收紧；保留检查、报错和计数之间的顺序及采样时刻。

- 从 spec 推导激励、期望与采样时刻。覆盖相关边界：复位与使能同拍、连续传输后停顿、空满、参数极值、符号边界、首次进位和非法恢复。多时钟域按各域事件记账，按事务顺序对照。
- 标明激励条件、采样沿与调度阶段、独立期望来源。载荷和有效位同拍比较，未知值用四态比较。各模块头英中双语；正文与区域标题用 `comment_language`，协议名、信号和机器标记保留原文。
- 设置超时及完成判据，失败打印首个周期、期望与实际。硬件设计的仿真激励与延迟放在 TB；纯仿真 DUT 可含规格约定的延迟。参数诊断沿用 `> INFO: [Verilog]`、`> WARNING: [Verilog]`、`> ERR: [Verilog]`。

遇到生成循环或条件展开时读取[`generate` 展开块](../readable-verilog-generate-block/SKILL.md)；声明或修改子程序时按种类读取[function](../readable-verilog-function/SKILL.md)或[task](../readable-verilog-task/SKILL.md)。

## 覆盖率分析与核查

用户要求覆盖率分析，或已有报告、数据库时，读取[覆盖率核查规范](references/coverage-review.md)。

1. **确认来源。** 核对工具版本、RTL 和测试台版本、参数、顶层及实例、激励、运行记录、统计窗口和排除项。来源冲突先核实。
2. **核查数据。** 按适用范围检查代码、功能、断言、需求等指标。分别核对 DUT 与测试台的命中数、总数、权重及合并规则。
3. **复核真实性。** 对照 RTL、覆盖点定义、场景、日志、波形和执行明细。定位异常值、未命中项与报告矛盾，不以百分比判断验证充分性。
4. **分析缺口。** 区分激励不足、不可达逻辑、合理排除、统计异常和依据不足。说明影响及补测建议。不得为提高分数修改 RTL、放宽检查或排除有效统计项。
5. **交接结果。** 向总调度和手册技能交付原始报告、覆盖范围、逐项核查依据、结论和缺口。区分功能仿真通过与覆盖目标达成。保留原始数值，未采集不填零。

仅补文档时复用已有资料，不自动重跑仿真、修改测试台或插入观察器。补测按已确认范围执行。

## 编译、运行、判读

无法编译、仿真超时或工具缺失时也交付题面要求的 Markdown。用 `--blocked-markdown <路径>` 记录阻塞；若 Python 本身不能启动，由当前宿主写同一文件。把实测失配和未取得的证据分开，已有源码改动附实际 diff。

调度返回 `write_testbench` 时，在 `tb_file` 指定的工程 `tb/` 路径编写自检台，使用 `tb_top`。手册阶段将说明写入 `tb_manual`。按 `case_files` 的顺序驱动每例的 `inputs`。按规格约定的时刻采样，每拍将 `output_ports` 中的真实 DUT 端口一起输出。每条轨迹行以 `RVG_TRACE ` 开头，后接含 `case`、`cycle`、`outputs` 的 JSON 对象。`case` 填当前场景 ID，`cycle` 从零计数，`outputs` 按实际端口名记录采样值。

用 `$display`、`$write` 或 `$strobe` 的常量格式串逐拍打印。将本拍输入保持到输出采样点，按场景核对实例参数。内置流程在临时 TB 副本中同步读取 DUT 端口。保留 `RVG_DUT` 给工具使用。遇到 `repair_trace` 时核对采样时刻、实际端口值及打印字段。

为声明组、过程、task/function 以及主要激励和超时 initial 块写用途说明。若返回 `document_testbench`，按回执行号补注释并续跑。全部检查完成后单独打印成功标记。首次错误或超时打印失败标记、诊断并以非零状态退出。直接执行 `resume_argv_template`，新设计默认使用 `PASS` 和 `FAIL`。行首 FAIL、带前缀的 *_FAIL、ERROR 和 FATAL 忽略大小写，失败优先。

每个 RVG_TRACE 行应为合法 JSON。TB 遇到四态数据时可输出带引号的 `"x"`、`"z"`；已约定无效且无独立检查点的载荷也可输出 `null`。避免直接用 %0d 把未知数据打印成裸 x。首次 verify 若报告 trace_error，按场景、拍号和端口修 TB 的序列化。保留 DUT 行为；对拍采用经用户确认的 valid_when 条款及显式检查点。

1. 核对 DUT/TB 顶层、源顺序、include 和向量路径。从能解析相对向量的目录运行；有头文件追加 `-I $includeDir`。默认用套件的 `iverilog -g2001` 和 `vvp`；指定其他仿真器时走工程已有入口。

   按规格确认表核对正式验收工具。普通功能仿真优先用套件 Icarus。若明确要求 XSim、Questa、VCS 等，先查现有回归脚本，在指定主机核对版本、库映射和运行条件，再用该工程入口重放自检。缺少入口或依赖时列明已检测的结果并向用户补问。内置 `verify` 的报告只证明该次 Icarus 运行；指定工具的验收引用该工具自己的命令、日志和自检结果。

```powershell
& $py -m verilog_generator verify @rtlFiles --top $designTop
& $py -m verilog_generator verify @rtlFiles $tbFile --top $tbTop --run --timeout 120 --pass-marker $passMarker --fail-marker $failMarker --report-dir reports/simulation
```

2. 新 TB 的成功、失败标记独立成行，检查 `self_check.pass_seen`、`fail_seen` 和进程退出码。失败或超时须非零。已有 TB 可按原判据验收；报告功能结果读 `functional_verdict`。未传标记或仅编译为 `not_checked`；正常运行并满足标记判据为 `pass`，自检失败为 `fail`。原 `passed` 保留进程/标记判定。完整调度的功能通过还须 golden 对拍成功。

完整任务已有最终 RTL 和 TB 时，先按 dispatch 的续跑命令验收；独立仿真或复现故障才直接调用 verify。指定 `--report-dir` 后，按摘要判读，需原始日志时读取 `report_path`。分别报告轨迹行数和规格定义的检查点数。
3. 报告顶层、工具、实测场景和自检证据。编译失败标明未运行仿真；首条错误或首次失配连同文件/行、输入、采样拍、实例路径和原始日志交[故障定位](../readable-verilog-debug/SKILL.md)。期望值或采样约定有疑问时，把场景与拍号交[模型](../readable-verilog-model/SKILL.md)复核；完整设计对拍通过后，将验证报告交[手册](../readable-verilog-manual/SKILL.md)出版。逐值对拍见[完整流程](../readable-verilog-rtl-implement/references/full-workflow.md)。

## Verilog 自检示例

这段 TB 检查一个 8 位使能寄存器。假设复位已释放，时钟半周期大于一个仿真时间单位。下降沿驱动输入，上升沿后采样，用四态比较捕获错误值和未知值。

```verilog
// 在使能沿写入一个已知字节，检查沿后输出。
initial begin
    @(negedge clk);
    en = 1'b1;
    d = 8'hA5;
    @(posedge clk);
    #1;
    if(q !== 8'hA5)begin
        $display("FAIL");
        $display("expected=a5 actual=%h", q);
        $finish_and_return(1);
    end
    $display("PASS");
    $finish;
end
```

[可运行的完整自检台](examples/tb_axis_packet_meter.v)

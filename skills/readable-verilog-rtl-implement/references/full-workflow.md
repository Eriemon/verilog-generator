# 用参考模型验收逐周期行为

已有外部期望数组的工程可使用下面的兼容入口。新完整设计由[总技能调度](../../readable-verilog-generator/references/dispatch.md)完成规格确认、模型执行和 golden 冻结。先确定采样沿和复位后的首个有效采样点；参考模型与 testbench 必须以同一时刻记录输出。

1. 在工程内准备符合[规格契约](../../readable-verilog-spec/references/contract.md)的完整规格，包括行为、默认参数、端口、实现、波形和带独立检查点的 `model_cases`。可参考[寄存器规格](../../readable-verilog-spec/references/capture-spec.json)。运行 `& $py -m verilog_generator dispatch --work-dir $work --task-type design`。按返回的动作展示本版 Markdown、波形与差异，请用户正式确认。确认记录和附件须与传入的 `$spec` 一致。仅有端口表与波形无法取得该记录。
2. 独立计算期望数组，按已批准的场景顺序驱动 TB。单输出老工程可逐拍打印 `RVG_TRACE <JSON值>`，例如数组 `[0,1]` 对应 `RVG_TRACE 0`、`RVG_TRACE 1`。输入保持到打印时刻。总拍数必须对应全部场景，多输出使用包含 `case`、`cycle`、`outputs` 的完整轨迹。
3. 排版 RTL，再用套件解释器（见总技能 `readable-verilog-generator` 的 `references/runtime.md`）运行下列命令，`$skill` 是RTL 实现技能 `readable-verilog-rtl-implement` 的绝对路径。`$out` 必须是新的目录；多文件可重复指定 `--source`、`--testbench` 和 `-I`。

```powershell
& $py "$skill/scripts/workflows/full.py" --spec $spec --out-dir $out --source $rtl --testbench $tb --top $tbTop --expected $expected
```

也可将模型技能产生的 `golden.json` 传给 `--expected`。原有纯轨迹测试台可省略标记。带自检的测试台应成对传入 `--pass-marker PASS --fail-marker FAIL`，成功行须完整匹配。即使进程正常退出，明确的 FAIL、ERROR 或 FATAL 也会阻止通过。

读取 `report.json` 中的 `review`、`simulation`、`dut_instance`、`trace_matches` 和 `passed`。标量轨迹必须能唯一对应一个实际输出。跟踪参数、输入或打印值不符时查 `problem`，轨迹与参考不一致时查 `first_mismatch`。遇到 `verify_external` 或 `synthesize_external`，用指定工具核对结果并保留原始报告。

只交付规格时运行 `& $py "$skill/scripts/workflows/specification.py" --spec $spec --out-dir $out`。附加 `--source $rtl` 核对模块名、端口顺序、方向和由当前实例数值参数展开的端口位宽；表达式无法求值时先澄清规格。输出为 `<模块>/<模块>_spec.md`、`<模块>/waveforms/<场景>.json` 和 `report.json`。

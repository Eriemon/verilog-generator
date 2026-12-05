# 用参考模型验收逐周期行为

已有外部期望数组的工程可使用下面的兼容入口。新完整设计由[总技能调度](../../readable-verilog-generator/references/dispatch.md)完成规格确认、模型执行和 golden 冻结。先确定采样沿和复位后的首个有效采样点；参考模型与 testbench 必须以同一时刻记录输出。

1. 写规格 JSON。单模块使用 `name`、有序 `ports` 和非空 `timing_diagrams`；多模块使用 `modules` 数组。每个端口声明 `name`、`direction`，按设计补充 `width` 和 `role`。每张时序图有唯一的 `id` 和非空 `wavejson.signal`，例如 `{"id":"stall","wavejson":{"signal":[{"name":"ready","wave":"10.1"}]}}`。
2. 根据规格编写独立 Python 参考模型，运行后保存非空 JSON 期望数组。生成 RTL 和自检 testbench。每次采样让 testbench 输出一行 `RVG_TRACE <JSON值>`。例如期望数组为 `[0,1]` 时，依次输出 `RVG_TRACE 0` 和 `RVG_TRACE 1`。
3. 排版 RTL，再用套件解释器（见总技能 `readable-verilog-generator` 的 `references/runtime.md`）运行下列命令，`$skill` 是RTL 实现技能 `readable-verilog-rtl-implement` 的绝对路径。`$out` 必须是新的目录；多文件可重复指定 `--source`、`--testbench` 和 `-I`。

```powershell
& $py "$skill/scripts/workflows/full.py" --spec $spec --out-dir $out --source $rtl --testbench $tb --top $tbTop --expected $expected
```

也可将模型技能产生的 `golden.json` 传给 `--expected`。读取 `report.json` 中的 `review`、`simulation`、`trace_matches` 和 `passed`。轨迹不一致时读取 `first_mismatch`，报告期望与实际。未进入仿真时报告阻断它的静态诊断。

只交付规格时运行 `& $py "$skill/scripts/workflows/specification.py" --spec $spec --out-dir $out`。附加 `--source $rtl` 核对模块名、端口顺序、方向和由当前实例数值参数展开的端口位宽；表达式无法求值时先澄清规格。输出为 `<模块>/<模块>_spec.md`、`<模块>/waveforms/<场景>.json` 和 `report.json`。

# Lattice · 报告读回、时钟覆盖与负裕量反例

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：约束文件被读取，但接口路径没有足够的时序依据

Radiant PDC 中仅由 ldc_set_location 指定了端口位置，并不等于有时钟或外部延迟。查 RDF 当前实现的 Source，优先区分板级 PDC、设计 SDC 与 IP 附加约束。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath board.pdc -Pattern 'ldc_set_location|create_clock|set_input_delay|set_output_delay'
```

- **判断与复验**　Diamond 在同一 implementation 的布线后 TRACE 中定位端点；iCEcube2 则用同次后端的 router 报告。若另一个工具只给出了 Fmax，不可用它替换 hold 检查和 I/O 覆盖；按各自工具补齐相关结果。
- **交付证据**　保留源约束、实现名、角、端点组及调整后该组的覆盖变化。

## 核查报告和约束

- 收集同一实现的器件、工作角、实际加载的约束文件和布线后报告。由时钟端口追到寄存器时钟脚，逐项核对派生时钟、I/O 延迟及路径例外的命中对象。对负裕量保留发起/捕获时钟、起点、终点和检查类型。
- 在本技能的 `examples` 目录用 Python 标准库演练。输入包括[单时钟要求](design_spec.json)、[主时钟约束](clock.sdc)和[教学读数](timing-readback.json)。

```shell
python ../scripts/check_timing_readback.py design_spec.json timing-readback.json
```

- [核对脚本](../scripts/check_timing_readback.py)预期对 10 ns、setup +0.32 ns、hold +0.08 ns 和完整覆盖返回 `timing_fields_match: true`。改为 `hold_slack_ns: -0.08` 或将无约束端点数改为 1，应非零退出。
- 实际工作要从原生报告转录数值并记录报告位置。无对应数据时保留未知；多时钟和多工作角应分别报告，再判断是否满足规格。

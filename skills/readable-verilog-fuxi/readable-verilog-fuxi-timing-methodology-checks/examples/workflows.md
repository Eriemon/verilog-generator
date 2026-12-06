# 京微齐力 Fuxi · 报告读回、时钟覆盖与负裕量反例

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：时钟名写有 120 MHz，SDC 周期实际是 8 ns

按 1000/周期（ns）换算，8 ns 对应 125 MHz，25 MHz 参考时钟则为 40 ns。若时钟名、工程规格和 SDC 数值不一致，先查 PLL 配置与本次报告确认设计意图；不能直接改数字以迎合名字。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath top.sdc -Pattern 'get_ports|get_pins'
```

- **判断与复验**　分别核对 get_ports 命中的输入和 get_pins 命中的 PLL 输出，再检查该域是否有受约束端点。相位偏移也应从实际配置/波形取得，不能从标识符截取。
- **交付证据**　列出规格、配置、约束和报告四列以及未解决项；仅在目标频率确认后比较修正前后的裕量。

## 核查报告和约束

- 收集同一实现的器件、工作角、实际加载的约束文件和布线后报告。由时钟端口追到寄存器时钟脚，逐项核对派生时钟、I/O 延迟及路径例外的命中对象。对负裕量保留发起/捕获时钟、起点、终点和检查类型。
- 在本技能的 `examples` 目录用 Python 标准库演练。输入包括[单时钟要求](design_spec.json)、[主时钟约束](clock.sdc)和[教学读数](timing-readback.json)。

```shell
python ../scripts/check_timing_readback.py design_spec.json timing-readback.json
```

- [核对脚本](../scripts/check_timing_readback.py)预期对 10 ns、setup +0.32 ns、hold +0.08 ns 和完整覆盖返回 `timing_fields_match: true`。改为 `hold_slack_ns: -0.08` 或将无约束端点数改为 1，应非零退出。
- 实际工作要从原生报告转录数值并记录报告位置。无对应数据时保留未知；多时钟和多工作角应分别报告，再判断是否满足规格。

# Microchip Libero SoC · 报告读回、时钟覆盖与负裕量反例

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## VERIFYTIMING 已结束，min 报告是否真的包含目标时钟？

Microchip 官方 SmartTime 的 `all_inputs` 示例把约束关联给 VERIFYTIMING，并分别检查 max 与 min CSV。下面用[最大延迟片段](max_constraint_rows.csv)和[最小延迟片段](min_constraint_rows.csv)演练取证。二者是教学行，不是完整时序报告。

```shell
python scripts/find_clock_rows.py examples/max_constraint_rows.csv examples/min_constraint_rows.csv --clock CLKIN
python scripts/find_clock_rows.py examples/max_constraint_rows.csv examples/min_constraint_rows.csv --clock CLK_OTHER
```

第一条应在两份文件各找到一行；第二条应非零退出。若用同一文件充当两份报告，脚本也拒绝。查看返回行中的周期、原报告表头及工作角，然后分别检查 setup、hold 和未约束端点；有时钟定义并不代表路径满足约束。[CSV 定位脚本](../scripts/find_clock_rows.py)

工程依据：Microchip 官方 Tcl 示例提交 `a3cd78e`，`SmartTime/all_inputs/src/common.tcl` 与 `checks.tcl`。其中 10 ns 时钟、2.1 ns 输入延迟和 1.2 ns 输出延迟是该示例的参数，不能直接作为另一板卡的接口预算。

## 核查报告和约束

- 收集同一实现的器件、工作角、实际加载的约束文件和布线后报告。由时钟端口追到寄存器时钟脚，逐项核对派生时钟、I/O 延迟及路径例外的命中对象。对负裕量保留发起/捕获时钟、起点、终点和检查类型。
- 在本技能的 `examples` 目录用 Python 标准库演练。输入包括[单时钟要求](design_spec.json)、[主时钟约束](clock.sdc)和[教学读数](timing-readback.json)。

```shell
python ../scripts/check_timing_readback.py design_spec.json timing-readback.json
```

- [核对脚本](../scripts/check_timing_readback.py)预期对 10 ns、setup +0.32 ns、hold +0.08 ns 和完整覆盖返回 `timing_fields_match: true`。改为 `hold_slack_ns: -0.08` 或将无约束端点数改为 1，应非零退出。
- 实际工作要从原生报告转录数值并记录报告位置。无对应数据时保留未知；多时钟和多工作角应分别报告，再判断是否满足规格。

---
name: readable-verilog-fuxi-timing-methodology-checks
description: Audit active clocks, timing exceptions, path coverage and setup and hold evidence from the selected implementation in Hercules Microelectronics Fuxi.
metadata:
  version: "v1.0.0"
---

# 京微齐力 Fuxi · 时序约束与路径覆盖检查

检查 Fuxi 实现中生效的时钟、I/O 与路径约束，评估覆盖和时序裕量。

## 输入与适用范围

用 HPR 识别目标器件与分析角，取得实际加载的 SDC、报告和板上参考频率。若经第三方 STA，记录所用网表和时序模型。

## 工程操作

1. 对照 get_ports 与 get_pins 解析出的端口和内部节点，沿生成时钟检查源、周期、相位。频率以已确认的规格与数值为准，不能从名字推断。
2. 按域核实未约束端点、相关时钟、外部延迟和例外；分开检查最差建立/保持路径并保存工作角。
3. 数据不齐时先取得报告；若要修改约束，比较前后同一组端点和分析条件。

## 从 Fuxi 的时钟源和分析角解释路径

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 查角与阶段 | 从 HPR 的工程参数和报告头取此次 timing_analysis_corner 及实现状态。 | 一份 typical 报告不能跨角使用。 |
| 查时钟 | 将 SDC get_ports 与 get_pins 的实际命中对象、周期和波形逐项对应；沿 PLL 确认倍分频与相位。 | 8 ns 与 120 MHz 名称不一致时，先判定设计意图，不能自动改约束。 |
| 查范围 | 按发起/捕获域列出无约束端点、I/O 延迟及例外，保存最差 setup/hold 路径并在相同角复验。 | 若转用第三方 STA，注明其 netlist、时序模型和输入约束，分开报告。 |

### 判断一次约束修正是否真正有效

核对本轮 HPR 活动约束与实现报告的目标，再从最差路径回到对应的时钟域。若必要时钟未分析，先调查约束对象和目标路径，保持原报告以便和重新实现结果比较。

就地核查命令（先把变量绑定到本次工程的文件或对象；文本命中需回到原生上下文确认）：

```powershell
[xml]$p = Get-Content -Raw -LiteralPath $hprFile
$p.AgateProject.'project-parameters'.param | Where-Object name -eq 'timing_analysis_corner'
Select-String -LiteralPath $sdcFile -Pattern 'get_ports|get_pins|create_clock'
```

## 执行入口

- [check_timing_readback.py](scripts/check_timing_readback.py)：对单时钟约束及转录的布线后读数检查周期、覆盖和建立/保持裕量；不代替完整 STA。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_timing_readback.py <规格.json> <报告字段.json>
```

## 验收与停止条件

给出各域结论和覆盖缺口。适配或位流完成不等价于目标时间条件已满足。

## 本技能示例

用 `$readable-verilog-fuxi-timing-methodology-checks 检查当前 .hpr 工程的两组时钟和实现报告，指出未覆盖端点及最差路径的发起/捕获时钟。` 调用。具体输入、正反例和复现命令见[报告读回、时钟覆盖与负裕量反例](examples/workflows.md)。

## 官方文档依据

- [京微齐力 Fuxi 官方产品说明](https://www.hercules-micro.com/index/index/core?id=12)
- [官方资料下载：Fuxi User Guide](https://www.hercules-micro.com/index/index/technology)

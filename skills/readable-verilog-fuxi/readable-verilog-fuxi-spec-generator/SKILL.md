---
name: readable-verilog-fuxi-spec-generator
description: Turn Fuxi FPGA requirements into an implementable specification by correlating HPR project settings, AOC I/O bindings, clocks and functional contracts.
metadata:
  version: "v1.0.0"
---

# 京微齐力 Fuxi · 设计规格编制与核对

把板级需求整理为适用于 Fuxi 工程的器件目标、接口契约和验收条件。

## 输入与适用范围

现有 HPR 提供 device、topModule 与 files/file；新工程从器件资料和原理图取得相同信息。

## 工程操作

1. 按逻辑功能整理数据方向、宽度、时钟、复位和输出条件。AOC 的 IO、封装脚、方向与电气标准须同时与板级设计对照。
2. 从 SDC 核对参考及派生时钟的数值与对象，从工程取得分析角；协议速率与时钟周期需分别注明。
3. 为目标行为列出可核实的输入和结果。需要 IP 或外设时记录约束来源，若接口、电平或器件有冲突先保留未决。

## 从板卡约束得到可核查的目标

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 目标 | 从 HPR 的 device、topModule、files 确认器件与逻辑顶层，按 PRJ_DIR 解析相对路径。 | 工程名与 HDL 根可不同；同名板卡也可能有不同封装。 |
| I/O | 从 AOC 按逻辑名读 pin_no、direction、io_standard，再对照原理图和 bank 电压，记录每个方向的物理作用。 | 只有脚号匹配而电气标准未核对时，不能签收硬件连接。 |
| 时序与行为 | 从 SDC 核实外部端口和内部 PLL 节点，写出有效沿、复位释放和持续速率的验证用例。 | 频率按数值与器件设置核对，不按信号名称中的数字推断。 |

### 需求如何变成可执行检查

用 HPR 工程读回设计根和活动文件，对照板级数据写明时钟、复位及端口极性。若旧 ACF 与工程同名，只把它作为历史产物；用当前顶层的一笔事务界定待验收行为。

## 执行入口

- [check_design_spec.py](scripts/check_design_spec.py)：单时钟规格字段检查；可选用 pyslang 核对给定顶层的正式端口。多时钟和板级约束须另外评审。
- [check_io_binding.py](scripts/check_io_binding.py)：对当前 AOC 中指定端口核对目标、方向、位置和电平；只覆盖指定端口。
- [check_project_inputs.py](scripts/check_project_inputs.py)：只读核对 HPR 目标与所列文件是否存在。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_design_spec.py <规格.json> [RTL 源文件 ...]
```

## 验收与停止条件

交付目标、逻辑与物理端口对应、时序要求和验收用例。XML 字段读回不证明已布局或板上连通。

## 本技能示例

用 `$readable-verilog-fuxi-spec-generator 根据当前 .hpr 工程、板卡引脚表与接口需求写规格，标出尚缺的复位极性、时钟频率和可验证的首笔事务。` 调用。具体输入、正反例和复现命令见[规格草案、目标对照与缺项反例](examples/workflows.md)。

## 官方文档依据

- [京微齐力 Fuxi 官方产品说明](https://www.hercules-micro.com/index/index/core?id=12)
- [官方资料下载：Fuxi User Guide](https://www.hercules-micro.com/index/index/technology)

---
name: readable-verilog-efinity-timing-methodology-checks
description: Audit Efinity routed clock coverage, timing exceptions and setup and hold slack using the STA Tcl shell and implementation reports.
metadata:
  version: "v1.0.0"
---

# Efinix Efinity · 时序约束与路径覆盖检查

对 Efinity 实现结果进行时序约束和覆盖审查，并将违规关联到具体路径。

## 输入与适用范围

取得本轮 XML 中的器件及时序模型、有效 SDC、接口约束生成记录、布线结果和待检查的域与角。

## 工程操作

1. 核实设计 SDC 与外设生成约束的读取顺序和对象；时钟、I/O 时间和路径例外分别对照实际器件及接口规格。
2. 用 sta_tclsh 在当前实现查询时钟、setup、hold 以及可用的覆盖诊断。保留目标时钟及两端时钟、端点和角；报告的存在本身不能证明时序满足。
3. 对修正前后使用同一组分析条件。若只取得单角或只查了部分域，标注范围并保留其余项。

## 确认时序工具加载的是所要求的约束与模型

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 建立环境 | 从 XML 核对 timing_model、器件和实现；再查实际载入的 SDC，尤其是用户约束与外设生成约束的合并顺序。 | 报告时钟名一样而模型不同，应分开验收。 |
| 查询 | 在已完成布线的工程用 sta_tclsh 分别取得时钟、setup、hold 摘要；查询对象是否存在，记录忽略约束或未分析端点。 | STA 命令返回不等于时钟约束命中目标对象。 |
| 复核 | 按角和路径组取最差起止点及裕量，修正时比较同组覆盖变化。 | 若缺一份报告或布线结果陈旧，先报告证据不足，不拼接旧结果。 |

### 判断一次约束修正是否真正有效

分开保存接口约束、工程时钟和当前实现的时序报告。对于外设接口派生出的时钟，读回路径实际使用的周期和时钟对象；若约束已读但没有对应路径，先检查边界端口再讨论裕量。

## 执行入口

- [check_timing_readback.py](scripts/check_timing_readback.py)：对单时钟约束及转录的布线后读数检查周期、覆盖和建立/保持裕量；不代替完整 STA。
- [report_sta.tcl](scripts/report_sta.tcl)：从有效的布线后工程调用 STA Tcl，产生时钟、setup 和 hold 报告；报告字段核对另行完成。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_timing_readback.py <规格.json> <报告字段.json>
```

## 验收与停止条件

交付原生报告、读数位置、未约束/忽略项和各角最差裕量。

## 本技能示例

用 `$readable-verilog-efinity-timing-methodology-checks 检查当前 Efinity 项目 XML的两组时钟和实现报告，指出未覆盖端点及最差路径的发起/捕获时钟。` 调用。具体输入、正反例和复现命令见[报告读回、时钟覆盖与负裕量反例](examples/workflows.md)。

## 官方文档依据

- [Efinity CLI 用户指南](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-CLI)
- [Efinity Timing Closure User Guide](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-TIMING)

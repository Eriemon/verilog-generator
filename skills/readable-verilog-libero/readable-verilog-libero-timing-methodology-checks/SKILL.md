---
name: readable-verilog-libero-timing-methodology-checks
description: Audit SmartTime constraints, clock coverage and setup and hold paths for the active Libero SoC implementation.
metadata:
  version: "v1.0.0"
---

# Microchip Libero SoC · 时序约束与路径覆盖检查

审查 Libero SmartTime 中生效的时钟、I/O 约束和多角路径。

## 输入与适用范围

确认设计根、器件速度级、布局阶段、Constraints Manager 关联给 VERIFYTIMING 的输入及参考接口预算。

## 工程操作

1. 从已实现副本运行 VERIFYTIMING，保留阶段状态、时钟与最大/最小延迟报告。项目导入 SDC 和阶段实际采用 SDC 必须分别核实。
2. 对照每个约束对象的命中情况、时钟域与边沿、工作角及未覆盖端点；检查路径例外有无改变本次验收的范围。
3. 在 max 和 min 结果中分别定位目标时钟及最差路径。出现时钟定义不代表所有路径有裕量，缺少任一份报告时不能拼用旧数据。

## 从阶段关联走到 SmartTime 两侧路径

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 前置 | 核对目标器件速度级、设计根、当前布局结果和本轮关联到 VERIFYTIMING 的约束。 | 约束文件已经 import 而未关联时，不能用存在性代替生效。 |
| 报告 | 分别从最大与最小延迟报告读取目标时钟、工作角及路径；保留原始约束对象和命中数量。 | 同一份 max 报告不能冒充 min 报告，时钟行存在不能证明所有端点受约束。 |
| 修复 | 缺时钟、空例外与真实负裕量分别处理；修改后按相同集合比较新增覆盖、最差端点和两类裕量。 | 若启用了多角分析，不能只挑满足时序的一角。 |

### 判断一次约束修正是否真正有效

确认约束已关联到本轮 Verify Timing，对目标时钟对分别检查 max 与 min 路径。从本次运行状态反查报告位置，避免从旧运行目录的同名报告提取最差端点。

就地核查命令（先把变量绑定到本次工程的文件或对象；文本命中需回到原生上下文确认）：

```powershell
Select-String -LiteralPath $projectTcl -Pattern 'organize_tool_files|VERIFYTIMING|FORMAT:CSV' -Context 0,1
```

## 执行入口

- [check_timing_readback.py](scripts/check_timing_readback.py)：对单时钟约束及转录的布线后读数检查周期、覆盖和建立/保持裕量；不代替完整 STA。
- [find_clock_rows.py](scripts/find_clock_rows.py)：分别在两份 SmartTime CSV 中找同一时钟约束的原始行，不推断裕量。
- [run_verifytiming.tcl](scripts/run_verifytiming.tcl)：LIBERO_PROJECT 指向工程副本时，用 Libero 调用 VERIFYTIMING 并读回状态。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_timing_readback.py <规格.json> <报告字段.json>
```

## 验收与停止条件

交付原始路径、时钟/角、覆盖和前后差异；记录数据足够判定的范围。

## 本技能示例

用 `$readable-verilog-libero-timing-methodology-checks 检查当前 Libero 工程与活动根的两组时钟和实现报告，指出未覆盖端点及最差路径的发起/捕获时钟。` 调用。具体输入、正反例和复现命令见[报告读回、时钟覆盖与负裕量反例](examples/workflows.md)。

## 官方文档依据

- [SmartTime 布线后分析与回标阶段](https://onlinedocs.microchip.com/oxy/GUID-AFCB5DCC-964F-4BE7-AA46-C756FA87ED7B-en-US-22/GUID-19433C68-C188-4952-B4CB-C85384DB239C.html)
- [Libero SoC Tcl Command Reference Guide](https://ww1.microchip.com/downloads/aemDocuments/documents/FPGA/swdocs/libero/libero_soc_tcl_cmd_ref_ug_2025_1.pdf)

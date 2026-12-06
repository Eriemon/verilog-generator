---
name: readable-verilog-td-spec-generator
description: Turn board requirements and an Anlogic TangDynasty project into a design specification covering device, pins, ports, clocks and acceptance checks.
metadata:
  version: "v1.0.0"
---

# 安路 TD · 设计规格编制与核对

将板级需求转换为 TD 可以实施和检查的设计规格。

## 输入与适用范围

读取目标器件、封装、板卡连接和预期行为。已有 .al 时分别确认工程名、逻辑顶层和原设计源，避免用工程文件名推测 HDL 根。

## 工程操作

1. 按数据方向、位宽、事务条件、时钟域与复位建立接口表。对片内 IP 或外设，先明确所需功能，再标明须由当前器件目录核实的实现选择。
2. 把物理端口对应到 ADC，把时钟、派生关系及 I/O 时间预算对应到 SDC。约束无法命中时保留实际名称与待解决的绑定。
3. 将边界条件写成可观察的输入、采样沿、预期结果和验收阶段；单时钟设计可额外用本地脚本与 RTL 声明对照。

## 从 AL、ADC 和 SDC 合并设计事实

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 工程对象 | 在 .al 中分别取 Name、HardWare/Device 和 TOP_MODULE/MODULE；只把 MODULE 作为 HDL 声明查找键。 | 工程名不同于顶层名时，保留两者，不改 RTL 迁就工程名。 |
| 外部接口 | 把 ADC 的位置、电气属性和原理图上的连接逐一映射到顶层方向/位宽；记录有效电平、采样沿、外设延迟依据。 | 缺板卡证据时可完成逻辑规格，物理一栏保留待确认。 |
| 域与周期 | 对 SDC 的每个时钟对象标明端口或内部网，再按事务写复位释放、首个有效边沿和允许停顿。 | 初始值未指定时不要把上电第一拍写成确定数据。 |

### 需求如何变成可执行检查

从 AL 活动顶层选一个实际输入。顺着 RTL、ADC 和 SDC 分别记录逻辑位、板上引脚和采样时钟。规格中若只写了封装脚，缺少极性和采样沿，该信号还不能生成有效自检。

就地核查命令（先把变量绑定到本次工程的文件或对象；文本命中需回到原生上下文确认）：

```powershell
[xml]$p = Get-Content -Raw -LiteralPath $projectFile
$p.Project.HardWare; $p.Project.TOP_MODULE
```

## 执行入口

- [check_design_spec.py](scripts/check_design_spec.py)：单时钟规格字段检查；可选用 pyslang 核对给定顶层的正式端口。多时钟和板级约束须另外评审。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_design_spec.py <规格.json> [RTL 源文件 ...]
```

## 验收与停止条件

交付规格、依据与未决项。影响接线或时序的缺口解决后才进入实现。

## 本技能示例

用 `$readable-verilog-td-spec-generator 根据当前 .al 工程、板卡引脚表与接口需求写规格，标出尚缺的复位极性、时钟频率和可验证的首笔事务。` 调用。具体输入、正反例和复现命令见[规格草案、目标对照与缺项反例](examples/workflows.md)。

## 官方文档依据

- [SWUG103 设计流程手册入口](https://www.anlogic.com/Cn/Index/search/wd/SWUG103)
- [SWUG200 时序约束手册入口](https://www.anlogic.com/Cn/Index/search/wd/SWUG200)

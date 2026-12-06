---
name: readable-verilog-libero-spec-generator
description: Turn board and interface requirements into a device-specific design specification and check a draft against RTL ports in Microchip Libero SoC.
metadata:
  version: "v1.0.0"
---

# Microchip Libero SoC · 设计规格编制与核对

形成与实际 Libero 器件、设计根及约束阶段对应的设计规格。

## 输入与适用范围

取得器件系列、die、封装、速度级、板级设计和预期功能。区分 HDL 顶层与 SmartDesign 设计根。

## 工程操作

1. 从端口与 IP 连接描述时钟域、复位、数据宽度、总线角色和有效事务；有 SoC 或外部接口时记录软硬件边界。
2. 将物理约束与封装对应，把时钟和 I/O 预算关联到实际使用的综合、布局或 VERIFYTIMING 阶段。源文件已导入还需核实工具关联。
3. 将每条功能和性能要求对应到行为检查、实现报告或板上观测，列出尚未确认的外部假设。

## 把器件、系统根与阶段性约束连成一份规格

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 身份 | 从 Libero 记录系列、die、封装、速度级和设计根；SmartDesign 根和纯 HDL 根分别说明。 | 同名工程或不同 kit 修订不能默认共享板级信号。 |
| 接口 | 按 master/slave 角色、时钟复位域、地址与中断说明软硬件接口；板外引脚与电气来自 PDC 和原理图。 | 没有地址窗口或复位释放约定时先记录未决，不生成貌似完整的连接。 |
| 约束/验收 | 说明哪些 SDC 需参与 SYNTHESIZE、PLACEROUTE、VERIFYTIMING，并列出功能验证与时序报告对应的条件。 | 导入约束但未关联到指定阶段时不能算该阶段已验收。 |

### 需求如何变成可执行检查

从 Libero 活动根确认 HDL 或 SmartDesign 顶层，再核对引脚与时钟约束关联到哪个工具阶段。对于 MSS 接口，分别注明硬块内部已有连接和 fabric 仍需提供的信号。

## 执行入口

- [check_design_spec.py](scripts/check_design_spec.py)：单时钟规格字段检查；可选用 pyslang 核对给定顶层的正式端口。多时钟和板级约束须另外评审。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_design_spec.py <规格.json> [RTL 源文件 ...]
```

## 验收与停止条件

交付设计根、器件及接口契约、有效约束与验收条件。无依据的管脚或时钟不填成确定值。

## 本技能示例

用 `$readable-verilog-libero-spec-generator 根据当前 Libero 工程与活动根、板卡引脚表与接口需求写规格，标出尚缺的复位极性、时钟频率和可验证的首笔事务。` 调用。具体输入、正反例和复现命令见[规格草案、目标对照与缺项反例](examples/workflows.md)。

## 官方文档依据

- [Libero SoC 官方帮助](https://onlinedocs.microchip.com/oxy/GUID-AFCB5DCC-964F-4BE7-AA46-C756FA87ED7B-en-US-22/index.html)
- [Libero：创建设计、配置组件与仿真源](https://onlinedocs.microchip.com/oxy/GUID-AFCB5DCC-964F-4BE7-AA46-C756FA87ED7B-en-US-22/GUID-BA52F539-E830-4341-B5FA-D07408FE99BC.html)

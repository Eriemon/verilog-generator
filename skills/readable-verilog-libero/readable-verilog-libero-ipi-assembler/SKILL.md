---
name: readable-verilog-libero-ipi-assembler
description: Assemble a Libero SmartDesign using native component, pin and interface connections. Resolve clock and reset domains, verify address ownership and generate the checked component.
metadata:
  version: "v1.0.0"
---

# Microchip Libero SoC · 多 IP 系统组装与连接验证

形成能展开和验证的系统级连接设计，明确端点、域及地址分配的所有权。

## 选择入口与准备材料

取得目标系列、设计根、组件名/VLNV、时钟复位关系、总线 master/slave、地址窗口和中断输入。已有设计须在工作副本中更新。

开始前应能定位：设计根、器件、实例与组件身份、接口角色、宽度、时钟/复位域、导出端口、地址窗口及中断分配。

## 工程操作

1. 从 Catalog/HDL 准备已生成的组件，在 SmartDesign 中实例化并命名。先连接各实例时钟及复位，再建立总线、标量端口和顶层导出；按实际需求显式处理未使用的端口。

2. 使用互连配置核对地址分配，按每个发起端检查窗口覆盖及重叠。跨域或变宽连接须由可识别的桥接组件承担；逐端确认其输入/输出时钟与复位。

3. 执行设计规则检查、生成组件并重新构建设计层次，确认顶层与新生成的 HDL 一致。移交原生 SmartDesign Tcl、配置源、地址表和生成日志。

SmartDesign Tcl 示例（传入工程已存在的实例和正式端口名）。先从工程导出的配置脚本确认名称，再在 SmartDesign 副本的原生 Tcl 中执行。

```tcl
sd_connect_pins -sd_name $system -pin_names [list $driver $sink]
generate_component -component_name $system
```

## 原生入口操作示例

在已打开的 SmartDesign 中取设计名、驱动端与受端完整 pin 名。连接端点后用设计检查定位未驱动输入或多驱动，再生成本次组件，复查 HDL 层次与约束。 [connect_design.tcl](scripts/connect_design.tcl)

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 连接器允许连线但后续 DRC 失败 | 逐端检查接口模式、方向、时钟/复位、宽度及缺少的桥；切勿以宽度截断消除告警。 | 回到第一对不兼容端点，记录应由哪个组件适配。 |
| 两个外设都能生成但软件只能访问一个 | 从同一 master 的地址空间查基址和窗口大小；查看译码是否启用、软件头文件是否为本轮结果。 | 同一空间窗口重叠必须解决，不同空间分开评估。 |
| 画布正确但上层展开失败 | 核对 wrapper 生成日期、顶层正式端口、有效源集及下层组件生成物。 | 交付原始连线、生成和父层验证三个独立结果。 |

## 证据与验收

画布保存、DRC 通过、生成 HDL、父设计展开与功能事务属于连续但不同的证据。

[check_system_connections.py](scripts/check_system_connections.py) 用于时钟域、连接、地址窗口与边界检查。把本轮原生系统导出的端点方向、宽度、时钟与复位归属，以及连接和地址窗口转录到 JSON。经宽度转换、CDC 或 reset bridge 时，在模型中写出桥的两侧端口，不能用一个例外开关吞掉不匹配。 原生设计还要针对总线协议、时钟频率、复位极性、中断、未使用端口和顶层展开逐项核对，此核查只覆盖转录的同步接口合同。

## 本技能示例

调用 `$readable-verilog-libero-ipi-assembler 在 SmartDesign 中接入一个总线从设备，说明接口、时钟和复位如何连接，检查地址窗口重叠并生成系统。`。从技能目录打开[检查系统边界、单一驱动及地址窗口](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附工程材料复核：

```shell
python scripts/check_system_connections.py examples/connected.json
python scripts/check_system_connections.py examples/overlap.json
```

第一条应有两条有效连接、两个地址窗口。第二条在同一 master 的地址空间形成重叠并非零退出。也可在工作副本改变 sink 的时钟域验证域错误。

## 官方文档依据

[Libero：创建可综合的 SmartDesign](https://onlinedocs.microchip.com/oxy/GUID-AFCB5DCC-964F-4BE7-AA46-C756FA87ED7B-en-US-22/GUID-2EA66641-4C77-4A0B-A0CE-4719C0388C24.html) · [Libero Design Flow：Debug Design 与 Identify](https://onlinedocs.microchip.com/oxy/GUID-AFCB5DCC-964F-4BE7-AA46-C756FA87ED7B-en-US-22/GUID-379E48FA-E0B8-467F-9C7B-F8731AB58130.html)

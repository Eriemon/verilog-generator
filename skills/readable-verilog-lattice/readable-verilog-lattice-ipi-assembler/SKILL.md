---
name: readable-verilog-lattice-ipi-assembler
description: Assemble a multi-IP system in Lattice Propel Builder. Connect interfaces, assign address windows, check clock and reset ownership, and verify the generated system boundary.
metadata:
  version: "v1.0.0"
---

# Lattice · 多 IP 系统组装与连接验证

形成能展开和验证的系统级连接设计，明确端点、域及地址分配的所有权。

## 选择入口与准备材料

系统编辑在 Propel Builder 中进行。联入 Diamond 或 Radiant 时，从该目标支持的导出流程取得生成顶层及实现输入；在 iCEcube2 项目中，首先确认该器件有对应的 Propel 支持和可导入的交付物。仅有若干 Verilog 包装时，可核对现有 HDL 连线，但无法重建可编辑的 Propel 系统图。

输入为目标板及器件、各 IP VLNV/实例名、总线角色、时钟/复位、地址窗口和外部端口，确保目标系列支持 Propel。

开始前应能定位：设计根、器件、实例与组件身份、接口角色、宽度、时钟/复位域、导出端口、地址窗口及中断分配。

## 工程操作

1. 在 Builder 实例化选中的组件，先连接时钟与复位，再连接总线接口及中断，明确时钟转换和位宽转换的位置。可用 Schematic View 检查接口和展开的成员。

2. 在 Address Mapping 为每个 master 核对可见 slave、基地址、大小和对齐。同一空间的重叠与不同 master 空间的合法复用必须分别判断。

3. 执行 Builder 的设计检查、生成系统并建立下游 Diamond/Radiant 工程。确认生成顶层、接口导出、软件地址定义和实际 HDL 属于同一轮；从上层编译验证实例绑定。

在 Propel Builder Tcl 会话中，从保存的系统读回总线两端的接口名，再连接接口。两端方向或协议不兼容时保留报错，不用标量线替换总线合同。

```tcl
sbp_connect_interface_net $master_interface $slave_interface
```

## 原生入口操作示例

在 Propel Builder 中打开系统并创建两个实例，取组件视图给出的发起端和目标端完整接口名。该操作创建一条接口网；地址分配、时钟、复位由各自视图验证，最后回读系统连线及生成结果。 [connect_interfaces.tcl](scripts/connect_interfaces.tcl)

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 连接器允许连线但后续 DRC 失败 | 逐端检查接口模式、方向、时钟/复位、宽度及缺少的桥；切勿以宽度截断消除告警。 | 回到第一对不兼容端点，记录应由哪个组件适配。 |
| 两个外设都能生成但软件只能访问一个 | 从同一 master 的地址空间查基址和窗口大小；查看译码是否启用、软件头文件是否为本轮结果。 | 同一空间窗口重叠必须解决，不同空间分开评估。 |
| 画布正确但上层展开失败 | 核对 wrapper 生成日期、顶层正式端口、有效源集及下层组件生成物。 | 交付原始连线、生成和父层验证三个独立结果。 |

## 证据与验收

原生 Tcl 需在 Propel 环境按 sbp_* 命令及当次参数运行；不能用 Diamond/Radiant 的 prj_* 工程命令代替系统连接。

[check_system_connections.py](scripts/check_system_connections.py) 用于时钟域、连接、地址窗口与边界检查。把本轮原生系统导出的端点方向、宽度、时钟与复位归属，以及连接和地址窗口转录到 JSON。经宽度转换、CDC 或 reset bridge 时，在模型中写出桥的两侧端口，不能用一个例外开关吞掉不匹配。 原生设计还要针对总线协议、时钟频率、复位极性、中断、未使用端口和顶层展开逐项核对，此核查只覆盖转录的同步接口合同。

## 本技能示例

调用 `$readable-verilog-lattice-ipi-assembler 在 Propel Builder 中接入一个总线从设备，说明接口、时钟和复位如何连接，检查地址窗口重叠并生成系统。`。从技能目录打开[检查系统边界、单一驱动及地址窗口](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附工程材料复核：

```shell
python scripts/check_system_connections.py examples/connected.json
python scripts/check_system_connections.py examples/overlap.json
```

第一条应有两条有效连接、两个地址窗口。第二条在同一 master 的地址空间形成重叠并非零退出。也可在工作副本改变 sink 的时钟域验证域错误。

## 官方文档依据

[Propel Builder 用户指南：模板、系统连接及生成](https://www.latticesemi.com/api/document/download?id=54644)

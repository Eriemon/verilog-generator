---
name: readable-verilog-pds-ipi-assembler
description: Assemble multiple modules and IPs in PDS Block Editor. Verify clocks, resets, connectivity and applicable address windows, then generate and elaborate the system wrapper.
metadata:
  version: "v1.0.0"
---

# 紫光同创 PDS · 多 IP 系统组装与连接验证

形成能展开和验证的系统级连接设计，明确端点、域及地址分配的所有权。

## 选择入口与准备材料

输入为模块/IP 实例、正式端口和方向、时钟/复位域、必要的 bus group、顶层连接及 SoC 地址需求。选择匹配实际器件的工程与 Block Design。

开始前应能定位：设计根、器件、实例与组件身份、接口角色、宽度、时钟/复位域、导出端口、地址窗口及中断分配。

## 工程操作

1. 在 Block Editor 添加该器件支持的 GTP、模块与所需 IP，先生成或恢复各实例。按照正式声明确认 group 展开后每条线的方向，区分用户顶层端口和内部连接。

2. 在设计视图完成合法端口之间的连接，按时钟域整理复位、使能和总线。检查多驱动、未连接必需输入、宽度变化与跨域桥；使用有地址的组件时结合 SoC 的实际地址配置核对。

3. 执行 Create Design Wrapper，明确采用生成件还是复制件，核实有效顶层绑定了哪一份。含 SoC 配置的工程按需在生成 wrapper 后执行 Export Hardware，并检查新 HPC。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 连接器允许连线但后续 DRC 失败 | 逐端检查接口模式、方向、时钟/复位、宽度及缺少的桥；切勿以宽度截断消除告警。 | 回到第一对不兼容端点，记录应由哪个组件适配。 |
| 两个外设都能生成但软件只能访问一个 | 从同一 master 的地址空间查基址和窗口大小；查看译码是否启用、软件头文件是否为本轮结果。 | 同一空间窗口重叠必须解决，不同空间分开评估。 |
| 画布正确但上层展开失败 | 核对 wrapper 生成日期、顶层正式端口、有效源集及下层组件生成物。 | 交付原始连线、生成和父层验证三个独立结果。 |

## 证据与验收

保存原生 block 描述、生成 wrapper、展开日志和必要的硬件移交文件；画布中有连线只证明编辑状态。

[check_system_connections.py](scripts/check_system_connections.py) 用于时钟域、连接、地址窗口与边界检查。把本轮原生系统导出的端点方向、宽度、时钟与复位归属，以及连接和地址窗口转录到 JSON。经宽度转换、CDC 或 reset bridge 时，在模型中写出桥的两侧端口，不能用一个例外开关吞掉不匹配。 原生设计还要针对总线协议、时钟频率、复位极性、中断、未使用端口和顶层展开逐项核对，此核查只覆盖转录的同步接口合同。

## 本技能示例

调用 `$readable-verilog-pds-ipi-assembler 在 Block Editor 中接入一个总线从设备，说明接口、时钟和复位如何连接，检查地址窗口重叠并生成系统。`。从技能目录打开[检查系统边界、单一驱动及地址窗口](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附工程材料复核：

```shell
python scripts/check_system_connections.py examples/connected.json
python scripts/check_system_connections.py examples/overlap.json
```

第一条应有两条有效连接、两个地址窗口。第二条在同一 master 的地址空间形成重叠并非零退出。也可在工作副本改变 sink 的时钟域验证域错误。

## 官方文档依据

[PDS 官方软件与随附用户手册](https://www.pangomicro.com/resources/software/pds/)

---
name: readable-verilog-fpga
description: Select FPGA device resources for a specified part or family. Use when choosing inference, a vendor primitive, or generated IP, or when checking primitive ports, simulation libraries, constraints, and resource mapping.
---

# FPGA 器件与原语

先读 spec 顶层的 `implementation_target`。普通计数、状态机、流水和可推断 RAM 可先写通用 RTL。需要差分 I/O、专用时钟、固定硬块或精确器件行为时，再确认厂商、器件族、完整料号和工具版本。已有工程从工程设置取实际 part，请用户确认冲突项。

按需求选一页，查目标器件族的声明、参数合法值和使用条件。

| 资源 | 需要作出的决定 |
|---|---|
| [时钟、复位、I/O、串并转换](references/clock-io.md) | 专用时钟网络、bank、差分方向、DDR 采样边沿 |
| [逻辑、存储与运算](references/logic-memory-dsp.md) | 推断方式、读写冲突、流水延迟、字节使能及资源映射 |
| [收发器、硬核与器件配置](references/hard-ip.md) | 原语、厂商宏或生成 IP 的边界、启动条件和模型 |
| [厂商与系列索引](references/device-families.md) | 找到对应系列的库指南、仿真模型与工具模板 |

把所选资源及理由写进模块的 implementation；逐项记录时钟、复位、延迟和替代方案的行为差异。例化时保留库中正式名称，工程包装层按功能命名；生成 IP 的正式端口可交给总线技能的 bus-ports 核对。规格与模型使用同一份外部行为约定，golden 独立于厂商仿真模型。

交付时说明证据：仿真报告对应哪种模型，综合后映射到哪些资源，实现后的时钟与 I/O 约束是否满足。只有行为模型时，标明已验证的功能范围。厂商库缺失时记录库名、工具版本和受阻步骤；禁止用空 stub 的通过结果证明原语功能。

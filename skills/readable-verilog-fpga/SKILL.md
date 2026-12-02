---
name: readable-verilog-fpga
description: Select FPGA device resources for a specified part or family. Use when choosing inference, a vendor primitive, or generated IP, or when checking primitive ports, simulation libraries, constraints, and resource mapping.
---

# FPGA 器件与原语

## 选择资源

1. 读取 spec 顶层 `implementation_target` 和已有工程的实际 part，有冲突时与用户确认。计数、状态机、流水及可推断 RAM 优先用通用 RTL。
2. 需要差分 I/O、专用时钟、固定硬块或精确器件行为时，确认厂商、器件族、完整料号及工具版本。只查本次资源对应的库声明、合法参数、使用条件和仿真模型。

| 资源 | 需要作出的决定 |
|---|---|
| [时钟、复位、I/O、串并转换](references/clock-io.md) | 专用时钟网络、bank、差分方向、DDR 采样边沿 |
| [逻辑、存储与运算](references/logic-memory-dsp.md) | 推断方式、读写冲突、流水延迟、字节使能及资源映射 |
| [收发器、硬核与器件配置](references/hard-ip.md) | 原语、厂商宏或生成 IP 的边界、启动条件和模型 |
| [厂商与系列索引](references/device-families.md) | 找到对应系列的库指南、仿真模型与工具模板 |

## 实现与验收

- 在模块 `implementation` 中记录资源选择、理由、时钟、复位、延迟及替代方案的行为差异。实例保留库中 formal 原名，包装层按功能命名；生成 IP 的端口由[总线](../readable-verilog-bus/SKILL.md)用 `bus-ports` 核对。
- spec 与模型共用外部行为约定；golden 独立于厂商模型。缺库时记录库名、版本及受阻步骤，空 stub 仅用于核对接口。
- 资源选择影响可见延迟或复位时交[规格](../readable-verilog-spec/SKILL.md)确认；绑定已定时把库声明、参数和约束交[生成](../readable-verilog-generate/SKILL.md)，库模型与测试条件交[验证](../readable-verilog-verify/SKILL.md)。
- 交付中分别给出实际仿真模型与功能覆盖、综合网表资源映射、实现后的时钟和 I/O 约束结果。

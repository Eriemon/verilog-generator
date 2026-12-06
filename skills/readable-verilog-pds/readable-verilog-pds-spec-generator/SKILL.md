---
name: readable-verilog-pds-spec-generator
description: Use when turning Pango FPGA requirements into a design specification and checking the target part, port directions, clock frequencies, connections, and unresolved requirements.
metadata:
  version: "v1.0.0"
---

# 紫光同创 PDS · 设计规格编制与核对

从需求或已有 PDS 工程生成可评审的 FPGA 设计规格。

## 输入与适用范围

确定设计目标、器件/封装、板级接口、已有顶层、工作时钟与预期验收；未知事实记录待决。

## 工程操作

1. 拆出功能模块与连接，给出端口方向、位宽、协议事件、复位与时钟域；把用户需求和器件映射决定分别记录。
2. 逐项检查 PDS 目标和约束输入。若从已有设计逆向梳理，核对真实模块、例化关系与活动约束，不将上一次综合结果写成新需求。
3. 将时序、容量、流量或行为要求落到可观察场景，说明允许的起始状态与采样边沿。按 check_spec 支持的数据结构检查已填写字段。

## 从需求、工程与实现事实分别提取契约

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 需求已给定 | 按模块写功能、可观测端口、时钟边沿和复位行为。把数据有效条件、首个可比拍及允许的不确定状态写入验收。 | 字段可解析不表示需求已确认，缺失外设依据保留待决。 |
| 已有 PDS 工程 | 从 .pds 的器件与活动设计源核对设计根；沿实例读取 IDF/正式端口。布局和时序约束另行对照 FDC。 | 旧网表反映旧输入；只有项目身份相同才可作为当前实现证据。 |
| 规划实现 | 把时钟/接口/资源要求交给各自阶段，分开列逻辑行为、IP 可配置能力和板级要求。 | 若核的位宽或时钟模式不支持请求，退回规格决策并说明可选项。 |

### 需求如何变成可执行检查

从 PDS 目标、顶层和当前 FDC 提取已知约束，再把未确定的接口或周期要求列为待确认。用一笔典型事务核对规格，明确何时接受输入、何时允许检查输出，避免把器件默认值写成设计需求。

## 执行入口

- [check_spec.py](scripts/check_spec.py)：核查 PDS 规格中的器件、模块、接口、连接与未决项。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_spec.py <规格.json>
```

## 验收与停止条件

交付设计规格、接口/连接表和待决项；fields_checked 之后仍需核对数值、外部依据和需求完整性。

## 本技能示例

用 `$readable-verilog-pds-spec-generator 根据当前 .pds 工程、板卡引脚表与接口需求写规格，标出尚缺的复位极性、时钟频率和可验证的首笔事务。` 调用。具体输入、正反例和复现命令见[规格草案、目标对照与缺项反例](examples/workflows.md)。

## 官方文档依据

- [Logos 系列 FPGA 数据手册，第 1 章](https://www.pangomicro.com/en/uploads/43087615_1711095655.pdf#page=11)

---
name: readable-verilog-lattice-spec-generator
description: Turn board and interface requirements into a device-specific design specification and check a draft against RTL ports in Lattice Diamond, Radiant or iCEcube2.
metadata:
  version: "v1.0.0"
---

# Lattice · 设计规格编制与核对

把设计请求转化为所选 Lattice 工具和器件能够实施的规格。

## 输入与适用范围

确认工程工具链、完整器件与封装、当前实现、源顶层及交付目标。共有器件不能单凭系列名称选择 EDA。

## 工程操作

1. Diamond 对照 LDF 与活动 LPF；Radiant 对照 RDF 中的 implementation、源和 PDC/SDC；iCEcube2 区分综合工程、P&R 输入与 PCF。记录逻辑端口到板级连接的依据。
2. 对接口逐项定义宽度、时钟、复位、事务与速率；对时钟区分输入、生成节点和约束阶段。IP 或原语选型保留器件限制。
3. 写出边界场景、可观察结果与所需分析阶段；当存在 RTL 时核对真实声明，不引用其他板卡的实现报告替代规格。

## 分辨同一板卡的三种工程上下文

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 工程身份 | Diamond 取 LDF 当前实现，Radiant 取 RDF 的 Implementation 与器件属性，iCEcube2 取 *_sbt.project 及所选前端。 | 单凭器件属于 iCE40 等系列不能自动决定工程入口。 |
| 工程到板级 | 按所选 flow 对照 LPF、PDC/SDC 或 PCF，分别登记逻辑端口、封装位置、电气属性与外部时钟要求。 | IP 评估板约束和项目约束重名时，核对实际源选择。 |
| 验收 | 将总线契约、配置接口和初始化需求关联到实际测试根/报告；把板级实测条件独立列出。 | 尚未确定板修订、PLL 参考或 bank 条件时返回草案。 |

### 需求如何变成可执行检查

先确定实际采用 Diamond、Radiant 还是 iCEcube2，并记录活动 implementation、器件和设计根。从该实现使用的约束提取时钟与 I/O；不能用另一个 implementation 的管脚分配证明当前规格。

## 执行入口

- [check_design_spec.py](scripts/check_design_spec.py)：单时钟规格字段检查；可选用 pyslang 核对给定顶层的正式端口。多时钟和板级约束须另外评审。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_design_spec.py <规格.json> [RTL 源文件 ...]
```

## 验收与停止条件

交付工具/器件身份、接口与时钟表、未决项和验收边界。

## 本技能示例

用 `$readable-verilog-lattice-spec-generator 根据当前 Radiant 工程及其活动实现、板卡引脚表与接口需求写规格，标出尚缺的复位极性、时钟频率和可验证的首笔事务。` 调用。具体输入、正反例和复现命令见[规格草案、目标对照与缺项反例](examples/workflows.md)。

## 官方文档依据

- [Diamond 工程与约束文档](https://www.latticesemi.com/Products/DesignSoftwareAndIP/FPGAandLDS/LatticeDiamond)
- [Radiant 工程与约束文档](https://www.latticesemi.com/radiant)
- [iCEcube2 用户指南与时序文档入口](https://www.latticesemi.com/iCEcube2)

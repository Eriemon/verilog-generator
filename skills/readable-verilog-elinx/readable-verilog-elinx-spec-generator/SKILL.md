---
name: readable-verilog-elinx-spec-generator
description: Translate eHiway eLinx board and interface requirements into a device-specific specification with clock, reset, SDC and acceptance criteria.
metadata:
  version: "v1.0.0"
---

# 中科亿海微 eLinx · 设计规格编制与核对

将板卡、数据通路或控制需求形成可交给 eLinx 实现者的规格。

## 输入与适用范围

从工程与板级资料提取器件、封装、顶层、外设连接和时钟依据，列出尚未决定的需求。

## 工程操作

1. 划定模块边界并记录端口、协议事件、时钟域、复位与数据有效条件。将功能正确性、延迟和持续吞吐拆成不同的验收项。
2. 按工程使用的物理约束与 SDC 核对命名、单位和适用阶段；需要 IP 时列明功能与时序要求，再由目标器件配置验证可实现性。
3. 为每条要求设计可观察的输入和结束条件。已有顶层时复核端口表；缺硬件信息时交付带未决项的草案。

## 把系统需求拆成可以分别验证的交付条件

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 目标 | 从原理图和工程识别实际系列、封装与逻辑根，把 I/O 物理约束和 SDC 的端口逐个对应。 | 只有数据率时，还需明确每拍接收量与有效信号。 |
| 资源与接口 | 为各通道说明时钟、异步边界、复位、缓存容量和拥塞行为；在 IP 核生成器核实参数和实现选择。 | 厂商支持某类 IP 并不证明当前型号或某个组合已经支持。 |
| 验收 | 分开定义单笔正确性、端到端延迟、持续吞吐及板级时序证据。 | 短用例逐字匹配不足以证明满载性能，保留未测试的工作条件。 |

### 需求如何变成可执行检查

从当前工程提取顶层、目标与时钟，再区分需要交付源码还是已展开网表。若下游收到 VQM，应保留对应的芯片、源变体及模块接口，否则同名顶层仍可能属于不同实现。

## 执行入口

- [check_design_spec.py](scripts/check_design_spec.py)：单时钟规格字段检查；可选用 pyslang 核对给定顶层的正式端口。多时钟和板级约束须另外评审。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_design_spec.py <规格.json> [RTL 源文件 ...]
```

## 验收与停止条件

给出规格、来源、目标阶段和剩余问题。短用例的结果不能替代满载或布线后时序验收。

## 本技能示例

用 `$readable-verilog-elinx-spec-generator 根据当前 eLinx 工程、板卡引脚表与接口需求写规格，标出尚缺的复位极性、时钟频率和可验证的首笔事务。` 调用。具体输入、正反例和复现命令见[规格草案、目标对照与缺项反例](examples/workflows.md)。

## 官方文档依据

- [亿灵思官方产品说明](https://www.ehiway.cn/pro/PMcAtVVDUh.html)

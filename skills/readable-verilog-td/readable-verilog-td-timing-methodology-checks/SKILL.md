---
name: readable-verilog-td-timing-methodology-checks
description: Audit Anlogic TangDynasty timing constraints, clock relationships, path exceptions and setup and hold coverage from implementation reports.
metadata:
  version: "v1.0.0"
---

# 安路 TD · 时序约束与路径覆盖检查

检查 TD 时钟和路径约束是否覆盖实际实现，并解释建立、保持和例外结果。

## 输入与适用范围

取得目标板时钟依据、本轮 SDC、约束读入消息、器件及同一实现的时序报告。先注明分析阶段与角。

## 工程操作

1. 先查主时钟对象和周期，沿 PLL、分频及门控路径核对生成时钟；ADC 可帮助定位物理端口，但不能代替时间预算。
2. 逐域核对端点、未约束路径、I/O 最小/最大延迟和例外命中范围。分别审查 setup 与 hold，读出最差起止点及其时钟。
3. 修正约束先验证对象命中数，再在相同目标和角重跑比较。若覆盖扩大，保留新增路径而非仅比较最差数值。

## 从时钟对象追到建立和保持路径

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 时钟建模 | 将 SDC 的 get_ports/get_nets 与真实节点、周期、边沿和派生源配对；用时钟报告核对命中对象。 | 时钟名存在却无用户寄存器时，不用该行的频率作验收。 |
| 路径覆盖 | 对每一对发起/捕获时钟分别列 setup 和 hold；列出忽略约束、异步穿越、无约束 I/O 和约束例外。 | 只在一类检查中生效的例外，不可当作两种检查都已关闭。 |
| 定位与复验 | 对最差路径保存起止点、工作角、裕量和违例端点数。修改定义后比较相同条件下的覆盖变化与最差路径。 | 若关键路径换了域，要交付新旧两组；单看 WNS 数字变好不足以证明原问题修复。 |

### 判断一次约束修正是否真正有效

在每个报告角分别选取同一个目的端，核对启动时钟、捕获时钟及约束例外。ADC 引脚配置正确只证明物理绑定成立；若时钟对象未匹配，记录 SDC 原语、目标名和覆盖的实际端点数。

## 执行入口

- [check_timing_readback.py](scripts/check_timing_readback.py)：对单时钟约束及转录的布线后读数检查周期、覆盖和建立/保持裕量；不代替完整 STA。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_timing_readback.py <规格.json> <报告字段.json>
```

## 验收与停止条件

交付约束来源、报告位置、覆盖数与最差裕量；缺端点或未加载约束时保留未验证项。

## 本技能示例

用 `$readable-verilog-td-timing-methodology-checks 检查当前 .al 工程的两组时钟和实现报告，指出未覆盖端点及最差路径的发起/捕获时钟。` 调用。具体输入、正反例和复现命令见[报告读回、时钟覆盖与负裕量反例](examples/workflows.md)。

## 官方文档依据

- [SWUG200 时序约束](https://www.anlogic.com/Cn/Index/search/wd/SWUG200)
- [SWUG201 时序工具](https://www.anlogic.com/Cn/Index/search/wd/SWUG201)

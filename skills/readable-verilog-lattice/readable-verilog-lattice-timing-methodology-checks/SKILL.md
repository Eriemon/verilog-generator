---
name: readable-verilog-lattice-timing-methodology-checks
description: Audit active clocks, timing exceptions, path coverage and setup and hold evidence from the selected implementation in Lattice Diamond, Radiant or iCEcube2.
metadata:
  version: "v1.0.0"
---

# Lattice · 时序约束与路径覆盖检查

按实际 Lattice 工具、实现和约束集检查时钟覆盖与 setup/hold 时序。

## 输入与适用范围

需要器件、前端、implementation、活动约束和同一轮布线结果。区分逻辑综合估计和实现后路径。

## 工程操作

1. Diamond 检查活动 LPF 和 Place & Route TRACE；Radiant 区分设计、板级和 IP 约束，在 post-route 时序中核对命中；iCEcube2 从选定前端传递的时序输入与后端 Timing Analyzer/router 报告取值。
2. 逐域检查时钟源和生成关系、min/max I/O 预算、例外范围以及未分析端点。物理位置或 PCF 只说明管脚信息。
3. 负裕量关联到起止点和分析角，修正后重跑同一工具链与目标。不同软件的指标保持原有定义。

## 在同一工具与实现中建立一致的计时口径

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| Diamond | 从活动 LPF 与该实现的 TRACE 定位时钟及端点，分开看物理位置和时序预算。 | 只拿到综合估算时停止布线后收敛结论。 |
| Radiant | 对照 RDF 当前实现所选 PDC/SDC，逐项核实主/派生时钟、IO 约束及 IP 约束对象，再查看 post-route 报告。 | IP 目录里存在约束并不说明实际被读入。 |
| iCEcube2 | 追前端传递的时序约束和实现后 router/Timing Analyzer 报告，记录速度级和相关路径。 | PCF 管脚位置不能替代时钟/外部延迟定义，缺失 min 或 hold 一侧要说明。 |

### 判断一次约束修正是否真正有效

Diamond 在当前实现的 TRACE 报告核对路径，Radiant 选择相应的 post-route 报告，iCEcube2 核对其 router/STA 输出。比较同工具、同角、同一 launch/capture 对的 setup 与 hold，避免跨阶段读数掩盖违例。

## 执行入口

- [check_timing_readback.py](scripts/check_timing_readback.py)：对单时钟约束及转录的布线后读数检查周期、覆盖和建立/保持裕量；不代替完整 STA。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_timing_readback.py <规格.json> <报告字段.json>
```

## 验收与停止条件

交付有效约束、时钟/角、覆盖情况、setup 和 hold 最差结果及其报告位置。

## 本技能示例

用 `$readable-verilog-lattice-timing-methodology-checks 检查当前 Radiant 工程及其活动实现的两组时钟和实现报告，指出未覆盖端点及最差路径的发起/捕获时钟。` 调用。具体输入、正反例和复现命令见[报告读回、时钟覆盖与负裕量反例](examples/workflows.md)。

## 官方文档依据

- [Diamond 工程与约束文档](https://www.latticesemi.com/Products/DesignSoftwareAndIP/FPGAandLDS/LatticeDiamond)
- [Radiant 工程与约束文档](https://www.latticesemi.com/radiant)
- [iCEcube2 用户指南与时序文档入口](https://www.latticesemi.com/iCEcube2)

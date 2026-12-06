---
name: readable-verilog-lattice-netlist-debug-insert
description: Insert and verify Reveal probes for Diamond EDIF and Radiant post-synthesis designs. Check signal names, capture depth and available resources.
metadata:
  version: "v1.0.0"
---

# Lattice · 网表调试探针配置与验证

按 Lattice 工程与调试阶段配置 Reveal 核，验证实际信号连接及资源预算。

## 输入与适用范围

确认使用的软件、网表格式、活动 implementation、采样时钟、信号位段和设备支持的调试入口。

## 工程操作

1. Diamond 在支持的 EDIF 流程中从 EDIF 层次逐位选网；HDL 流程的名称不能直接代表综合网表。Radiant 按综合器保留要求生成网表，然后在 Reveal Inserter 选择 Post-Synthesis。iCEcube2 先确认工程已有的可用调试流程。
2. 指定采集与触发信号、窗口、深度与时钟。保存配置并读回真实节点和位顺序；资源不足或部分总线不可见时保留差异，不能用同序号的其他网代替。
3. 在目标 implementation 插入并构建，结合映射资源与时序报告评估开销。只有用户要求板上分析时才加载配套实现并执行捕获。

## 按来源选择实际可探测的信号表示

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| Diamond EDIF | 以综合网表中的实际层次与独立网名分配 probe。总线若被拆位，逐位建立原 RTL 到 EDIF 的映射。 | 若当前项目进入纯 HDL 插入流程，只能声称源级插入。 |
| Radiant | 在受支持的综合设置中保留调试信号，运行综合并从 Post-Synthesis 界面选网；为每个域单列时钟与窗口。 | 重生成后节点或位序变化时重新绑定，不沿用旧的探针列表。 |
| 实现边界 | 保存原生配置、核深度及插入前后映射资源和时序。iCEcube2 没有本项目可确认的网表入口时停在候选信号与观测需求。 | 后续板上操作由匹配的配置与编程映像继续。 |

### 决定能否从配置进入实现

从实际支持的 Reveal 入口确定是在源码层还是综合网表层选择信号。对经优化消失的位段，回到该点的网表层次与时钟域查证，同时比对实现资源与插入时的采集深度。

## 执行入口

- [check_probe_readback.py](scripts/check_probe_readback.py)：将一个采样组的计划与读回逐项对比，包括时钟、深度、探针角色/位宽、触发条件及存储预算。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_probe_readback.py <采样计划.json> <配置读回.json>
```

## 验收与停止条件

交付计划与实际连接对照，分别报告配置、实现与采集。iCEcube2 无相应网表入口时仅报告已确认的节点和限制。

## 本技能示例

用 `$readable-verilog-lattice-netlist-debug-insert 为当前 Radiant 工程及其活动实现中的请求信号建立 Reveal Analyzer 调试配置，确认采样时钟、触发位序及本轮实现接受的探针。` 调用。具体输入、正反例和复现命令见[实际探针配置与不匹配反例](examples/workflows.md)。

## 官方文档依据

- [Diamond Reveal：EDIF 的信号表示与资源检查](https://www.latticesemi.com/api/document/download?id=51423#page=2)
- [Radiant Reveal：Post-Synthesis 调试流程](https://www.latticesemi.com/api/document/download?id=54789#page=11)
- [iCEcube2 用户指南与时序文档入口](https://www.latticesemi.com/iCEcube2)

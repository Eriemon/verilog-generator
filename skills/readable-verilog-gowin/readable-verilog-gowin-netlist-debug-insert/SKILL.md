---
name: readable-verilog-gowin-netlist-debug-insert
description: Insert Gowin Analyzer Oscilloscope probes on post-synthesis nets and verify the selected signals, trigger roles and capture resources.
metadata:
  version: "v1.0.0"
---

# 高云 Gowin EDA · 网表调试探针配置与验证

在综合后的 Gowin 网表上配置 GAO 探针，区分配置读回、带核实现与实际采集。

## 输入与适用范围

取得工程与器件、本轮综合结果、目标层次、位段、采样时钟和可用存储。对已有配置先辨认类型。

## 工程操作

1. 选择 For Post-Synthesis Netlist 并使用 .gao；.rao 属于 RTL 阶段。按当前网表搜索真实网络，分别选择采集与触发所需信号，逐位核对总线顺序。
2. 设置深度、窗口、触发位置及存储实现，读回 Trigger Ports 与 Capture Signals。若某网只作触发而要求在波形中可见，补齐采集配置。
3. 保存后重新打开并验证工程引用；需要时运行 Place & Route，核对本轮 GAO 位流、资源及与原设计的时序差异。

## 核对 GAO 配置从属的阶段和信号角色

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 配置类型 | 需要综合网表时在 GAO Config File 中选择 For Post-Synthesis Netlist，并记录工程、器件及所用 .gao。 | .rao 是 RTL 配置，改扩展名不会得到本轮综合网表的节点。 |
| 信号选择 | 在本轮网表按层次和位段选真实节点，区分 Trigger Ports 和 Capture Signals；明确采样时钟与数据位方向。 | 触发可见但采集缺位时先修角色，不把触发条件中的所有位自动算成波形数据。 |
| 实现 | 比较配置中的窗口数、采集量与资源类型。重开保存配置，再以本轮布局布线日志与新码流确认核存在。 | 配置读回、位流实现和在线捕获各自记录状态。 |

### 决定能否从配置进入实现

从 .gao 读回触发和采集通道后，用当前网表逐位核对选择项。若 GAO 配置在工程里但实现没有纳入，先检查活动文件和目标构建；实现成功后才用配套映像及采集数据判断事件是否发生。

## 执行入口

- [check_probe_readback.py](scripts/check_probe_readback.py)：将一个采样组的计划与读回逐项对比，包括时钟、深度、探针角色/位宽、触发条件及存储预算。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_probe_readback.py <采样计划.json> <配置读回.json>
```

## 验收与停止条件

列出配置状态、实现状态、已触发的采样数据。无法找到的网或不足的存储需指出具体位段及资源。

## 本技能示例

用 `$readable-verilog-gowin-netlist-debug-insert 为当前 .gprj 工程中的请求信号建立 GAO 调试配置，确认采样时钟、触发位序及本轮实现接受的探针。` 调用。具体输入、正反例和复现命令见[实际探针配置与不匹配反例](examples/workflows.md)。

## 官方文档依据

- [SUG114 在线逻辑分析仪用户指南](https://cdn.gowinsemi.com.cn/SUG114.pdf#page=15)

---
name: readable-verilog-libero-netlist-debug-insert
description: Verify SmartDebug post-layout probe insertion in a supported Libero SoC project, including net-to-pin assignments and incremental routing.
metadata:
  version: "v1.0.0"
---

# Microchip Libero SoC · 布局后网表到外部管脚的探针插入

在器件支持的 Libero SmartDebug Probe Insertion 流程中，将布局后内部网引至可测 I/O。

## 输入与适用范围

取得已布局工程、具体器件、目标网、管脚占用与板卡测点，核实是否授权增量布线和重新编程。该功能交付的是外部观测点。

## 工程操作

1. 从 Libero 打开 SmartDebug 的 Debug FPGA Array，选择 Probe Insertion；若在独立模式或目标不支持，应先说明限制。不要将 Active Probe、Live Probe 和布线插入视为同一操作。
2. 把实际网表节点、封装脚与板上可测点一一对应，检查占用、电气条件与冲突。若只要求计划，停在分配预览和读回。
3. 授权实施时执行对应重布线并核实工具报告，注意该流程可能自动重新编程；在板上用外部测量设备记录所分配测点的活动。

## 核对目标网、物理观测点与重新编程边界

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 模式 | 确定当前是 Libero 内启动的 SmartDebug Probe Insertion，确认器件和布局数据库支持增量路由；独立 DDC 会话有功能限制。 | 如果只需 Active Probe 读寄存器，避免走改变布线的路径。 |
| 映射 | 把每一内部网、封装脚、占用和板上接头对应成表，检查两个逻辑观察点是否落在同一物理脚。 | 软件允许选择不等于硬件电气适合，必须对照板卡接线。 |
| 实施 | 只做规划时交付预览；获准实施后保存增量布线与时序结果，记录自动/手动重新编程的目标。 | 可测点映射、器件编程和外部仪器捕获是三项独立状态。 |

### 先固定可测点与当前用途

1. 记录目标网、原有封装脚用途、空闲测点和板卡连线。在预览中排除复用、冲突或电气条件不合适的管脚，然后交付待执行映射。
2. 增量布线改变实现，不应自动沿用以前的映像与时序报告。获准实施后核对本次布局后结果、重新编程状态与测点实际活动。
3. 只需读寄存器时使用 Active Probe；需要引出物理测点时才进入 Probe Insertion，避免让读回请求触发不需要的工程修改。

## 执行入口

- [check_probe_pins.py](scripts/check_probe_pins.py)：按允许使用的外测管脚核对布局后网名映射，并拒绝重复占用。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_probe_pins.py <分配计划.json> <映射读回.json>
```

## 验收与停止条件

分别交付计划映射、实际读回、增量布线结果和硬件证据。此流程不设置片上分析仪采样深度。

## 本技能示例

调用示例：`$readable-verilog-libero-netlist-debug-insert 在已布局的 Libero 设计中，用 Probe Insertion 为 frame_valid 选择空闲封装脚，核对板上测点并交付分配预览。` 脚本输入、增量布线核验和冲突示例见[实际探针配置与不匹配反例](examples/workflows.md)。

## 官方文档依据

- [SmartDebug：Probe Insertion 与重新编程](https://onlinedocs.microchip.com/oxy/GUID-7A1C7D25-908D-4003-9212-0CE8E7EF5F1C-en-US-3/GUID-4ED8E4A4-3808-4106-B8C5-677122C60002.html)
- [SmartDebug：运行模式与限制](https://onlinedocs.microchip.com/oxy/GUID-AFCB5DCC-964F-4BE7-AA46-C756FA87ED7B-en-US-22/GUID-FE25F1F5-48D3-42D5-AAB9-226AFA442DA7.html)

---
name: readable-verilog-libero-hw-pcie-link-debug
description: Diagnose PolarFire PCIe bring-up using the applicable SmartDebug status and endpoint signals together with host-side speed, width and link readiness.
metadata:
  version: "v1.0.0"
---

# Microchip Libero SoC · PCIe 链路训练与协商诊断

给出可追溯的链路状态迁移与协商结果，并在适当层级停止排查。

## 选择入口与准备材料

取得 PCIESS 实例、端点或根端口角色、目标 lane/速率及当前主机地址。双控制器工程要标清 PCIe0/PCIe1。

开始前应能定位：目标控制器/功能、板槽/主机、期望代际和宽度、参考钟、PERST、时间戳、原始 LTSSM、原生状态编码表和主机读回。

## 工程操作

1. 在支持该器件的 SmartDebug PCIe Debug 中读取 LTSSM 和链路状态，并与主机 LnkSta 对照。注意某些组合对双实例显示的 Data Rate/Link Width 有限制，应以当前发行说明和独立主机记录确认。

2. 若不达 L0，先查 PERST、参考时钟、lane 连接及主机插槽模式，再记录反复出现的训练状态。低功耗状态的支持按 PolarFire PCIESS 手册核对，不套用其他端点状态机。

3. 达到 L0 后持续观察是否重新训练或降宽，主机能读配置空间不等于应用 DMA 通路正常。明确是否仅需链路诊断，再决定是否检查 BAR/事务。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| Detect/Polling 循环 | 将首次复位释放与第一次有效状态对齐，检查 refclk、lane 连线、端点与根端模式。 | 保留状态序列，不能用最后一帧代替时间线。 |
| L0 但降速或降宽 | 对照链路两端的能力、目标配置与实际协商结果；先排板槽及可用通道数量。 | 按需求阈值判定，低于目标记录为降级链路。 |
| 已枚举但事务超时 | 若活动窗口中协商达标，转查 BAR、映射、复位域或 DMA；若反复 Recovery 则仍在链路层。 | 分别报告训练、枚举和业务事务，避免跨层归因。 |

## 证据与验收

交付状态序列、端点/根端双方身份、协商结果以及只读诊断边界。

[check_link_trace.py](scripts/check_link_trace.py) 用于训练时间线、链路就绪、协商速率与宽度。保存厂商原始状态值并据当前 IP 的编码表译码。CSV 的 rate_gt_s 和 lanes 是协商结果，非 capability、吞吐率或配置上限；选取一个要求处于活动传输状态的连续观察窗口。 一次 L0 快照、设备枚举、持续达到目标和应用层搬数是四项不同证据。存在合法省电转换时，应按测试目标另选活动窗口，不能把 L1 当作永久掉链。

## 本技能示例

调用 `$readable-verilog-libero-hw-pcie-link-debug 依据当前 Libero 工程与活动根生成的 PCIe 核及本次采样，查明链路停在训练、降宽还是已进入稳定 L0，并与主机侧状态核对。`。从技能目录打开[从多次状态观察判断链路](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_link_trace.py examples/link.csv --rate 5 --lanes 2 --samples 3
python scripts/check_link_trace.py examples/link.csv --rate 5 --lanes 4 --samples 3
```

前者可确认教学窗口连续三次达到 Gen2 x2，后者因只协商到两条 lane 而非零退出。把最后一行改为 Recovery，则不再满足要求。

## 官方文档依据

[PolarFire PCIESS 链路状态及 SmartDebug 调试](https://onlinedocs.microchip.com/oxy/GUID-E54C85EF-C33B-4E1E-A006-276B04B0FF9B-en-US-12/GUID-6B8D9332-04FA-4C21-9B83-9D7CE2B6A235.html) · [Libero Design Flow：Debug Design 与 Identify](https://onlinedocs.microchip.com/oxy/GUID-AFCB5DCC-964F-4BE7-AA46-C756FA87ED7B-en-US-22/GUID-379E48FA-E0B8-467F-9C7B-F8731AB58130.html)

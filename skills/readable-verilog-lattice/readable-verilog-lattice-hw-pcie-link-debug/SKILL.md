---
name: readable-verilog-lattice-hw-pcie-link-debug
description: Correlate the supported Lattice PCIe core's training state with clock, reset, link readiness and host negotiation to diagnose unstable or degraded links.
metadata:
  version: "v1.0.0"
---

# Lattice · PCIe 链路训练与协商诊断

给出可追溯的链路状态迁移与协商结果，并在适当层级停止排查。

## 选择入口与准备材料

先按目标器件和 IP 明确 LTSSM 编码及采集入口。若使用厂商 PCIe Sample Demo，其观察端口和 Reveal 配置只对本示例映像有效。

开始前应能定位：目标控制器/功能、板槽/主机、期望代际和宽度、参考钟、PERST、时间戳、原始 LTSSM、原生状态编码表和主机读回。

## 工程操作

1. 核对 PCIe 参考时钟、复位、lane 连接、端点/根端口角色；在 Reveal 中触发训练状态变化，保存第一次进入 L0 和随后的恢复/降档记录。

2. 对照主机配置空间的 Link Status 与 Link Capability，并记录与实际板槽匹配的功能号。若只观测到一个 L0 样本，再取稳定窗口；有 L0 仍降为较少 lane 时查连线和协商策略。

3. 链路满足要求后才进一步检查配置事务、BAR 或传输层。若原生 IP 未暴露某种状态，报告可见字段并注明缺项。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| Detect/Polling 循环 | 将首次复位释放与第一次有效状态对齐，检查 refclk、lane 连线、端点与根端模式。 | 保留状态序列，不能用最后一帧代替时间线。 |
| L0 但降速或降宽 | 对照链路两端的能力、目标配置与实际协商结果；先排板槽及可用通道数量。 | 按需求阈值判定，低于目标记录为降级链路。 |
| 已枚举但事务超时 | 若活动窗口中协商达标，转查 BAR、映射、复位域或 DMA；若反复 Recovery 则仍在链路层。 | 分别报告训练、枚举和业务事务，避免跨层归因。 |

## 证据与验收

使用当前系列 PCIe 核手册译码。Diamond/Radiant 与 iCEcube2 的器件和 IP 能力不同，不能移用另一个系列的调试核心。

[check_link_trace.py](scripts/check_link_trace.py) 用于训练时间线、链路就绪、协商速率与宽度。保存厂商原始状态值并据当前 IP 的编码表译码。CSV 的 rate_gt_s 和 lanes 是协商结果，非 capability、吞吐率或配置上限；选取一个要求处于活动传输状态的连续观察窗口。 一次 L0 快照、设备枚举、持续达到目标和应用层搬数是四项不同证据。存在合法省电转换时，应按测试目标另选活动窗口，不能把 L1 当作永久掉链。

## 本技能示例

调用 `$readable-verilog-lattice-hw-pcie-link-debug 依据当前 Radiant 工程及其活动实现生成的 PCIe 核及本次采样，查明链路停在训练、降宽还是已进入稳定 L0，并与主机侧状态核对。`。从技能目录打开[从多次状态观察判断链路](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_link_trace.py examples/link.csv --rate 5 --lanes 2 --samples 3
python scripts/check_link_trace.py examples/link.csv --rate 5 --lanes 4 --samples 3
```

前者可确认教学窗口连续三次达到 Gen2 x2，后者因只协商到两条 lane 而非零退出。把最后一行改为 Recovery，则不再满足要求。

## 官方文档依据

[TN1271 PCIe 示例与 LTSSM 调试](https://www.latticesemi.com/api/document/download?id=50151)

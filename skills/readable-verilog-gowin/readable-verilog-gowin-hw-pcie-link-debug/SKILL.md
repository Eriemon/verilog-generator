---
name: readable-verilog-gowin-hw-pcie-link-debug
description: Trace Gowin PCI Express controller initialization and link training, correlate the decoded state with negotiated host speed and width, and identify loss of link.
metadata:
  version: "v1.0.0"
---

# 高云 Gowin EDA · PCIe 链路训练与协商诊断

给出可追溯的链路状态迁移与协商结果，并在适当层级停止排查。

## 选择入口与准备材料

取得 PCIe IP 配置、可用 lane 数、最高支持速度、主机拓扑与状态接口。先确认设备是否被主机识别。

开始前应能定位：目标控制器/功能、板槽/主机、期望代际和宽度、参考钟、PERST、时间戳、原始 LTSSM、原生状态编码表和主机读回。

## 工程操作

1. 按控制器手册的 Controller Status Interface 表将实际 LTSSM 编码映射为状态名，结合链路状态而不是只看一个 ready 位。用 GAO 捕获复位至稳定阶段。

2. 将主机报告的 LnkCap 与 LnkSta 分开，只将协商出的速率/宽度与目标比较。停在 Detect、反复 Polling 或 Recovery、进入 L0 后降速分别沿不同方向查。

3. 若物理链路稳定且达到目标，再交给 BAR 枚举、地址窗口或 DMA 测试。避免为排查软件事务而直接重置正常工作的链路。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| Detect/Polling 循环 | 将首次复位释放与第一次有效状态对齐，检查 refclk、lane 连线、端点与根端模式。 | 保留状态序列，不能用最后一帧代替时间线。 |
| L0 但降速或降宽 | 对照链路两端的能力、目标配置与实际协商结果；先排板槽及可用通道数量。 | 按需求阈值判定，低于目标记录为降级链路。 |
| 已枚举但事务超时 | 若活动窗口中协商达标，转查 BAR、映射、复位域或 DMA；若反复 Recovery 则仍在链路层。 | 分别报告训练、枚举和业务事务，避免跨层归因。 |

## 证据与验收

交付原始编码表位置、状态序列、主机读回和仍未达到的指标。

[check_link_trace.py](scripts/check_link_trace.py) 用于训练时间线、链路就绪、协商速率与宽度。保存厂商原始状态值并据当前 IP 的编码表译码。CSV 的 rate_gt_s 和 lanes 是协商结果，非 capability、吞吐率或配置上限；选取一个要求处于活动传输状态的连续观察窗口。 一次 L0 快照、设备枚举、持续达到目标和应用层搬数是四项不同证据。存在合法省电转换时，应按测试目标另选活动窗口，不能把 L1 当作永久掉链。

## 本技能示例

调用 `$readable-verilog-gowin-hw-pcie-link-debug 依据当前 .gprj 工程生成的 PCIe 核及本次采样，查明链路停在训练、降宽还是已进入稳定 L0，并与主机侧状态核对。`。从技能目录打开[从多次状态观察判断链路](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_link_trace.py examples/link.csv --rate 5 --lanes 2 --samples 3
python scripts/check_link_trace.py examples/link.csv --rate 5 --lanes 4 --samples 3
```

前者可确认教学窗口连续三次达到 Gen2 x2，后者因只协商到两条 lane 而非零退出。把最后一行改为 Recovery，则不再满足要求。

## 官方文档依据

[PCI Express Controller 状态接口表](https://www.gowinsemi.com/upload/database_doc/2490/document/669a3b1d64272.pdf#page=19) · [SUG114 在线逻辑分析仪](https://cdn.gowinsemi.com.cn/SUG114.pdf)

---
name: readable-verilog-efinity-hw-pcie-link-debug
description: Diagnose supported Efinix PCIe interfaces from PHY and link-training signals, board reset and clock conditions, and independently observed host negotiation.
metadata:
  version: "v1.0.0"
---

# Efinix Efinity · PCIe 链路训练与协商诊断

给出可追溯的链路状态迁移与协商结果，并在适当层级停止排查。

## 选择入口与准备材料

适用于 Transceiver Debugger 教程和目标 PCIe IP 支持的板卡。核对 PCIe 控制器、host 根端口、物理 lane 和项目宣称的代际/宽度。

开始前应能定位：目标控制器/功能、板槽/主机、期望代际和宽度、参考钟、PERST、时间戳、原始 LTSSM、原生状态编码表和主机读回。

## 工程操作

1. 在 Transceiver Debugger 中读取 PHY 状态和 PCIe link status，记录 LTSSM 名称、实际速度和宽度。对比主机 LnkSta；两边信息必须来自同一功能和时间窗。

2. 若未达 L0，保持记录并从参考时钟、端点复位、接收检测及训练状态分支排查。达到 L0 但协商档位低时检查可用 lane、主机槽位和两端 capability。

3. 稳定性测试要跨多次观察或系统规定窗口，保存重新训练和复位时间。若任务在链路层已经完成，应用层 DMA 不作为必经步骤。

## 按观测结果处理

以 Ti375 PCIe 板的参考设计为例，在 Debugger 同时读 `q0_cmn_ready`、`q0_link_status` 和 `q0_ltssm_state`。该设计的 link status 为 2 时数据链路层仍在初始化，为 3 时才完成；使用本核手册解码 LTSSM。接着读取 `negotiated_link_speed` 和 `negotiated_link_width` 与主机对照。把初始化中、稳定工作、重新训练三个观测窗口分别保留。

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| Detect/Polling 循环 | 将首次复位释放与第一次有效状态对齐，检查 refclk、lane 连线、端点与根端模式。 | 保留状态序列，不能用最后一帧代替时间线。 |
| L0 但降速或降宽 | 对照链路两端的能力、目标配置与实际协商结果；先排板槽及可用通道数量。 | 按需求阈值判定，低于目标记录为降级链路。 |
| 已枚举但事务超时 | 若活动窗口中协商达标，转查 BAR、映射、复位域或 DMA；若反复 Recovery 则仍在链路层。 | 分别报告训练、枚举和业务事务，避免跨层归因。 |

## 证据与验收

官方示例中的目标代际与 lane 数仅说明该示例，实际验收值来自当前板卡契约。

[check_link_trace.py](scripts/check_link_trace.py) 用于训练时间线、链路就绪、协商速率与宽度。保存厂商原始状态值并据当前 IP 的编码表译码。CSV 的 rate_gt_s 和 lanes 是协商结果，非 capability、吞吐率或配置上限；选取一个要求处于活动传输状态的连续观察窗口。 一次 L0 快照、设备枚举、持续达到目标和应用层搬数是四项不同证据。存在合法省电转换时，应按测试目标另选活动窗口，不能把 L1 当作永久掉链。

## 本技能示例

调用 `$readable-verilog-efinity-hw-pcie-link-debug 依据当前 Efinity 项目 XML生成的 PCIe 核及本次采样，查明链路停在训练、降宽还是已进入稳定 L0，并与主机侧状态核对。`。从技能目录打开[从多次状态观察判断链路](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_link_trace.py examples/link.csv --rate 5 --lanes 2 --samples 3
python scripts/check_link_trace.py examples/link.csv --rate 5 --lanes 4 --samples 3
```

前者可确认教学窗口连续三次达到 Gen2 x2，后者因只协商到两条 lane 而非零退出。把最后一行改为 Recovery，则不再满足要求。

## 官方文档依据

[Ti375 PCIe 板用户手册，Debugger 观测字段](https://www.efinixinc.com/docs/ti375-pcie-ea-board-ug-v1.1.pdf#page=13)

[Efinity Transceiver Debugger Tutorial](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=EFN-XCVR-DEBUG)

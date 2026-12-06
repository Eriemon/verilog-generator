---
name: readable-verilog-pds-hw-pcie-link-debug
description: Diagnose Pango PCIe training and data-link readiness from the selected controller's status signals and host-negotiated speed and width.
metadata:
  version: "v1.0.0"
---

# 紫光同创 PDS · PCIe 链路训练与协商诊断

给出可追溯的链路状态迁移与协商结果，并在适当层级停止排查。

## 选择入口与准备材料

确认器件支持 PCIe、实际生成的 IP 及协议代际。取得本轮 wrapper 声明、参考时钟与复位关系、主机槽位和目标 lane 数。

开始前应能定位：目标控制器/功能、板槽/主机、期望代际和宽度、参考钟、PERST、时间戳、原始 LTSSM、原生状态编码表和主机读回。

## 工程操作

1. 在使用相应 Pango PCIe 封装的工程中，分别观察 smlh_ltssm_state、smlh_link_up、rdlh_link_up；具体位宽和状态编码以本项目的生成声明与核心手册为准。

2. 用实现中存在的调试通路捕获状态演进。物理层与数据链路层指示分开记录，再从主机配置空间读取协商速率与宽度。两侧观察不同步时不能从单点快照定位故障。

3. 若状态前进但链路层未就绪，先查训练序列、复位释放与对端能力；若两侧均为正常状态但应用不可访问，再查 BAR、地址和事务。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| Detect/Polling 循环 | 将首次复位释放与第一次有效状态对齐，检查 refclk、lane 连线、端点与根端模式。 | 保留状态序列，不能用最后一帧代替时间线。 |
| L0 但降速或降宽 | 对照链路两端的能力、目标配置与实际协商结果；先排板槽及可用通道数量。 | 按需求阈值判定，低于目标记录为降级链路。 |
| 已枚举但事务超时 | 若活动窗口中协商达标，转查 BAR、映射、复位域或 DMA；若反复 Recovery 则仍在链路层。 | 分别报告训练、枚举和业务事务，避免跨层归因。 |

## 证据与验收

器件/板卡支持页只说明硬件能力；端口对照来自公开 Pango 生成工程 pango_pcie_top.v。最终寄存器及状态释义取当前 IP 随附手册。

[check_link_trace.py](scripts/check_link_trace.py) 用于训练时间线、链路就绪、协商速率与宽度。保存厂商原始状态值并据当前 IP 的编码表译码。CSV 的 rate_gt_s 和 lanes 是协商结果，非 capability、吞吐率或配置上限；选取一个要求处于活动传输状态的连续观察窗口。 一次 L0 快照、设备枚举、持续达到目标和应用层搬数是四项不同证据。存在合法省电转换时，应按测试目标另选活动窗口，不能把 L1 当作永久掉链。

## 本技能示例

调用 `$readable-verilog-pds-hw-pcie-link-debug 依据当前 .pds 工程生成的 PCIe 核及本次采样，查明链路停在训练、降宽还是已进入稳定 L0，并与主机侧状态核对。`。从技能目录打开[从多次状态观察判断链路](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_link_trace.py examples/link.csv --rate 5 --lanes 2 --samples 3
python scripts/check_link_trace.py examples/link.csv --rate 5 --lanes 4 --samples 3
```

前者可确认教学窗口连续三次达到 Gen2 x2，后者因只协商到两条 lane 而非零退出。把最后一行改为 Recovery，则不再满足要求。

## 官方文档依据

[Logos2 PCIe 开发板与配置资料](https://www.pangomicro.com/product/logos_family/195.html) · [PDS 官方软件与随附用户手册](https://www.pangomicro.com/resources/software/pds/)

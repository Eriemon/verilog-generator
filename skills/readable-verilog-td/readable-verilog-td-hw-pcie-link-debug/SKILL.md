---
name: readable-verilog-td-hw-pcie-link-debug
description: Diagnose PCIe bring-up on a supported Anlogic PH device by correlating core status and host link negotiation with reset, clock and training progress.
metadata:
  version: "v1.0.0"
---

# 安路 TD · PCIe 链路训练与协商诊断

给出可追溯的链路状态迁移与协商结果，并在适当层级停止排查。

## 选择入口与准备材料

取得当前 PH 系列 PCIe IP、板卡端点/根端口角色、目标速率/宽度和本次复位范围，确认能同时看到主机与 FPGA 侧证据。

开始前应能定位：目标控制器/功能、板槽/主机、期望代际和宽度、参考钟、PERST、时间戳、原始 LTSSM、原生状态编码表和主机读回。

## 工程操作

1. 在生成封装中定位实际 LTSSM、link-up 和当前速率输出。PH2 的公开配置分别暴露 tl_ltssm、pl_ltssm、pl_link_up、tl_cfg_current_link_speed；其他型号按相应 PCIe 手册重新确认。

2. 先核对 refclk、PERST# 和 LTSSM 使能时序，用 ChipWatcher 采集状态序列，再从主机 PCI 配置空间读 Link Capability 和 Link Status。保留具体功能号与采样时刻。

3. 若两侧都停在 Detect，先查物理连接、时钟与复位；若反复进入 Recovery，比较可用 lane、速率与对端能力；L0 后 BAR/DMA 失败属于独立事务问题。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| Detect/Polling 循环 | 将首次复位释放与第一次有效状态对齐，检查 refclk、lane 连线、端点与根端模式。 | 保留状态序列，不能用最后一帧代替时间线。 |
| L0 但降速或降宽 | 对照链路两端的能力、目标配置与实际协商结果；先排板槽及可用通道数量。 | 按需求阈值判定，低于目标记录为降级链路。 |
| 已枚举但事务超时 | 若活动窗口中协商达标，转查 BAR、映射、复位域或 DMA；若反复 Recovery 则仍在链路层。 | 分别报告训练、枚举和业务事务，避免跨层归因。 |

## 证据与验收

按该核状态表译码，不用其他厂家 L0 数值。主机枚举是一个阶段；协商速率、宽度及稳定窗口要另行验收。

[check_link_trace.py](scripts/check_link_trace.py) 用于训练时间线、链路就绪、协商速率与宽度。保存厂商原始状态值并据当前 IP 的编码表译码。CSV 的 rate_gt_s 和 lanes 是协商结果，非 capability、吞吐率或配置上限；选取一个要求处于活动传输状态的连续观察窗口。 一次 L0 快照、设备枚举、持续达到目标和应用层搬数是四项不同证据。存在合法省电转换时，应按测试目标另选活动窗口，不能把 L1 当作永久掉链。

## 本技能示例

调用 `$readable-verilog-td-hw-pcie-link-debug 依据当前 .al 工程生成的 PCIe 核及本次采样，查明链路停在训练、降宽还是已进入稳定 L0，并与主机侧状态核对。`。从技能目录打开[从多次状态观察判断链路](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_link_trace.py examples/link.csv --rate 5 --lanes 2 --samples 3
python scripts/check_link_trace.py examples/link.csv --rate 5 --lanes 4 --samples 3
```

前者可确认教学窗口连续三次达到 Gen2 x2，后者因只协商到两条 lane 而非零退出。把最后一行改为 Recovery，则不再满足要求。

## 官方文档依据

[安路 UG1112 PCIe 手册入口](https://www.anlogic.com/Cn/Index/search/wd/UG1112) · [安路技术 FAQ：器件、编译与在线调试](https://tech.anlogic.com/Cn/Index/index/p/2/cate/32/cates/44.html)

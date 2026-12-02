# QSFP 接口设计

## 模块边界

示例 `qsfp_cage_manager` 管理 FPGA 板上的四通道模块笼。先选模块料号、形态、管理存储映射与承载协议，再选择以太网 PCS、光传输或其他协议 IP。

## 位宽与参数

经典 QSFP 系列每方向四条高速 lane，每条为一对差分线，即 P/N 各 4 位引脚向量。管理端是独立的两线总线；主机侧并行数据宽度和频率由协议 IP 决定。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_qsfp_modprs_n / i_qsfp_int_n | 输入，各 1 位 | 模块存在与中断低有效，采样进入管理域前同步并按板规处理热插拔。 |
| o_qsfp_modsel_n / o_qsfp_reset_n / o_qsfp_lpmode | 输出，各 1 位 | 低选择、低复位，LPMode 高请求低功耗（依模块能力）。 |
| io_qsfp_scl / io_qsfp_sda | 双向，各 1 位 | 管理总线开漏；释放后读回引脚，核对板上上拉。 |
| o_qsfp_tx_p / o_qsfp_tx_n / i_qsfp_rx_p / i_qsfp_rx_n | 输出/输入，每个 P 或 N 向量 4 位 | 由 GT/专用引脚承载高速 lane，映射到板级差分对。 |

</div>

## 功能实现

分开处理模块存在、管理响应、光/电链路健康和用户数据就绪。用模块标识选择 SFF-8636 等相应管理映射；CMIS 模块须按其自身状态机访问。明确 cage、lane 索引和极性翻转。

## 输入组合与预期效果

- ModPrsL=0 但模块尚在初始化：只报告存在，按就绪和等待时间安排管理读。
- 四条 lane 中一条失锁：检查是四条独立业务还是一个绑定链路，再决定影响范围。

参考：[SNIA QSFP 解决方案](https://www.snia.org/sff-qsfp-transceiver-solutions) · [SFF-8636](https://members.snia.org/document/dl/26712)。

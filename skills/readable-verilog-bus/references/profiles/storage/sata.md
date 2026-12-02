# SATA 接口设计

## 模块边界

示例 sata_host_adapter 对接 host IP，分别记录 GT/OOB、FIS、ATA 命令及应用请求的负责层。

## 位宽与参数

每方向一对差分线，用户 FIS 示例每拍 32 位。块大小和支持的命令集由设备报告。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| o_sata_tx_p / o_sata_tx_n / i_sata_rx_p / i_sata_rx_n | 出/出/入/入，各 1 位 | 经 GT 连接差分对。 |
| i_sata_link_up / i_sata_fis_valid / i_sata_fis_data | 输入，1/1/32 位 | 本地接收 FIS，依据核的接收条件消费。 |

</div>

## 功能实现

区分物理建链、IDENTIFY 返回、数据传输和设备终态。若系统使用标准 AHCI HBA，则在命令表和 DMA 层实现。

## 输入组合与预期效果

- 写请求 FIS 发出而盘未回报完成时不得释放命令槽；链路复位后按策略处理在途请求。

参考：[SATA-IO](https://sata-io.org/)。

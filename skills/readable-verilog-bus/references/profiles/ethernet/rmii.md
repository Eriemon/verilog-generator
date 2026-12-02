# RMII 接口设计

## 模块边界

示例 `rmii_mac_tx` 提供两位发送通路。确认 REF_CLK 的板级来源与 PHY 速度状态。

## 位宽与参数

TXD/RXD 固定 `[1:0]`，REF_CLK、TX_EN、CRS_DV 各 1 位。每字节四个 dibit；10 Mb/s 的重复规则改变有效推进节拍，线宽仍为 2。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| i_rmii_ref_clk | 输入，1 位 | 常用 50 MHz 参考，按上升沿计拍。 |
| o_rmii_txd / o_rmii_tx_en | 输出，2/1 位 | 使能为高期间发送 dibit。 |
| i_rmii_rxd / i_rmii_crs_dv | 输入，2/1 位 | 接收数据与合并的载波/数据有效指示，按 RMII 时序解码。 |

</div>

## 功能实现

100 Mb/s 时每拍一个 dibit，10 Mb/s 降低有效推进速率。接收尾部须处理 CRS_DV 的规定行为。

## 输入组合与预期效果

- 100 Mb/s 发送 0xE4：从低位向高位四拍依次为 00、01、10、11。10 Mb/s 下按十个参考周期一个 dibit 核对。

参考：[以太网接口族与厂商端口文档](../ethernet.md)。

# RGMII-ID 接口设计

## 模块边界

示例 `rgmii_phy_delay_port` 对接支持内部延迟的 PHY。逻辑信号与 [RGMII](rgmii.md) 相同；配置文件必须区分 RX、TX 两方向由哪端提供 skew。

## 位宽与参数

与 RGMII 相同，每方向 4 位 DDR 数据和 1 位控制、1 根时钟；内部延迟选项只改变相位。不要因延迟配置而改变数据位宽或 lane 编号。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| o_rgmii_tx_clk / o_rgmii_txd / o_rgmii_tx_ctl | 输出，1/4/1 位 | EN 与 EN XOR ER 随对应半字节送出；时序以 PHY 实际采样端定义。 |
| i_rgmii_rx_clk / i_rgmii_rxd / i_rgmii_rx_ctl | 输入，1/4/1 位 | 接收两沿取数；输入延时约束反映 PHY/PCB 实际延迟。 |

</div>

## 功能实现

在板级表中记录 PHY 寄存器/strap、FPGA I/O 延时和 PCB 走线差，逐方向核对；选定的内部延迟只计入一次。

## 输入组合与预期效果

- 以 0xA5 测高低半字节次序，再核对两沿 setup/hold。若 RTL 回环通过而上板误码，比较 PHY 延时配置与引脚约束。

参考：[以太网接口族与厂商端口文档](../ethernet.md)。

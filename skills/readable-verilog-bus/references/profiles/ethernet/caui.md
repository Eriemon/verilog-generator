# CAUI 接口设计

## 模块边界

例为 MAC/PCS 到外部 PHY 的 100G 系统。指定代际、芯片到芯片/到模块边界，确认两端的 lane 数和速率。

## 位宽与参数

经典 CAUI-10：10×10.3125 GBd；CAUI-4：4×25.78125 GBd，均为本页所述 NRZ 配置。内部 PCS 虚拟 lane 数、并行总线位数分别记录。

## 端口与采样

<div align="center">

| 示例信号 | 方向与位宽 | 功能及采样条件 |
|:---:|:---:|:---:|
| o_caui_tx_p / o_caui_tx_n / i_caui_rx_p / i_caui_rx_n | 出/出/入/入，各 C_LANES 位 | 由所选变体确定 C_LANES=10 或 4。 |
| i_caui_refclk_p / i_caui_refclk_n | 输入，各 1 位 | 例为振荡器送 GT 的板级参考。 |

</div>

## 功能实现

选择 [CAUI-10](caui-10.md) 或 [CAUI-4](caui-4.md)，不能仅以总业务速率判断两端可直接连线。

## 输入组合与预期效果

- 一端 CAUI-10、另一端 CAUI-4 即使都是 100G，仍需匹配的 gearbox/PHY 或重新选型。

参考：[IEEE 802.3ba 架构及 AUI 分界](https://www.ieee802.org/3/time_adhoc/public/apr09/dambrosia_03_0509.pdf) · [AMD CMAC 产品配置](https://docs.amd.com/r/en-US/pg203-cmac-usplus/Product-Specification)。

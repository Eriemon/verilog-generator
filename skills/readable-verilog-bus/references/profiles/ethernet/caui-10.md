# CAUI-10 接口设计

## 模块边界

示例 caui_ten_lane_phy 面向十 lane AUI；确认板上实际连接、GT 资源及远端 PHY。

## 位宽与参数

每方向 10 对、每对 10.3125 GBd NRZ。例用 10 位状态向量对应电气 lane，PCS lane 号须另有映射。

## 端口与采样

<div align="center">

| 示例信号 | 方向与位宽 | 功能及采样条件 |
|:---:|:---:|:---:|
| o_caui_tx_p / o_caui_tx_n / i_caui_rx_p / i_caui_rx_n | 出/出/入/入，各 10 位 | 物理 lane 0..9 各自一对。 |
| i_caui_rx_lane_ready | 本地输入，10 位 | 每个 GT 通道的就绪状态，不等于聚合链路完成对齐。 |

</div>

## 功能实现

按引脚表核对十路位置、通道极性和参考时钟分组；MAC 数据接口仍按所选核定义。

## 输入组合与预期效果

- 仅第九号 lane 失锁时检查告警映射与聚合状态，避免把它计成另一独立端口故障。

参考：[IEEE 802.3ba 架构及 AUI 分界](https://www.ieee802.org/3/time_adhoc/public/apr09/dambrosia_03_0509.pdf) · [AMD CMAC 产品配置](https://docs.amd.com/r/en-US/pg203-cmac-usplus/Product-Specification)。

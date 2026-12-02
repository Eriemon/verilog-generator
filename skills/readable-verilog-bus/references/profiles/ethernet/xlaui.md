# XLAUI 接口设计

## 模块边界

示例 xlaui_port 对接 40G PHY/模块侧，记录 MAC、PCS、PMA 的实际拆分位置。

## 位宽与参数

经典 XLAUI 每方向 4×10.3125 GBd NRZ，40GBASE-R 编码；本地并行接口宽与 GT 配置及用户时钟有关。

## 端口与采样

<div align="center">

| 示例信号 | 方向与位宽 | 功能及采样条件 |
|:---:|:---:|:---:|
| o_xlaui_tx_p / o_xlaui_tx_n / i_xlaui_rx_p / i_xlaui_rx_n | 出/出/入/入，每个 4 位 | 四对 TX、四对 RX，分别约束 GT 位置与极性。 |
| i_xlaui_lane_lock / i_xlaui_pcs_aligned | 本地输入，示例 4/1 位 | 从相应 PHY/PCS 获得的状态，与串行引脚分开。 |

</div>

## 功能实现

确认 lane 绑定、对端及板级损耗预算；PCS 对齐状态须来自真实负责该功能的核。

## 输入组合与预期效果

- 四个 lane 均有信号但未完成 PCS 对齐时保持端口未就绪。验证聚合 40G 与四个独立 10G 业务分别使用合适的配置。

参考：[IEEE 802.3ba 架构及 AUI 分界](https://www.ieee802.org/3/time_adhoc/public/apr09/dambrosia_03_0509.pdf) · [AMD CMAC 产品配置](https://docs.amd.com/r/en-US/pg203-cmac-usplus/Product-Specification)。

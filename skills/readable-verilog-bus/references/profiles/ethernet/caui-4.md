# CAUI-4 接口设计

## 模块边界

示例 caui_four_lane_port 连接四 lane 主机电气接口；模块管理和 Ethernet FEC 选型需结合具体系统。

## 位宽与参数

每方向 4 对、每对 25.78125 GBd NRZ。四 lane 不能按四个独立 MAC 解释。

## 端口与采样

<div align="center">

| 示例信号 | 方向与位宽 | 功能及采样条件 |
|:---:|:---:|:---:|
| o_caui_tx_p / o_caui_tx_n / i_caui_rx_p / i_caui_rx_n | 出/出/入/入，各 4 位 | 串行通道交给 GT。 |
| i_caui_block_lock / i_caui_aligned | 输入，实际 PCS 定义/1 位 | 记录是 PCS lane 状态还是 GT 状态再映射到管理域。 |

</div>

## 功能实现

核对 C2C/C2M 边界、通道损耗与 PHY/gearbox 职责。不要把 CAUI-4 直接当作 QSFP28 管理接口。

## 输入组合与预期效果

- 逐 lane 注入独特测试图样核对物理映射；链路误码与帧层错误分别计数。

参考：[IEEE 802.3ba 架构及 AUI 分界](https://www.ieee802.org/3/time_adhoc/public/apr09/dambrosia_03_0509.pdf) · [AMD CMAC 产品配置](https://docs.amd.com/r/en-US/pg203-cmac-usplus/Product-Specification)。

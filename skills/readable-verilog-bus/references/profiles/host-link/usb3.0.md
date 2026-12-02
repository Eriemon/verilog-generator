# USB3.0 接口设计

## 模块边界

示例 usb3_gen1_device 对接 Device 控制器的 Bulk IN 端点。板上 SuperSpeed TX/RX 各一对；若器件对外提供 PIPE 或 FIFO 用户口，则按该核声明另列。USB 2.0 的 D+/D− 是独立路径。

## 位宽与参数

USB 3.0 的单 lane 每方向 5 Gbit/s，使用 8b/10b；不能用此线速直接作为应用有效吞吐。示例用户数据 32 位，字节有效 4 位，包长和 burst 由端点描述符配置。

## 端口与采样

<div align="center">

| 示例信号 | 方向与位宽 | 功能及采样条件 |
|:---:|:---:|:---:|
| o_usb3_tx_p / o_usb3_tx_n / i_usb3_rx_p / i_usb3_rx_n | 出/出/入/入，各 1 位 | 若集成 PHY，差分对分别经高速收发器对接板上走线。 |
| o_usb3_in_data / o_usb3_in_keep / o_usb3_in_valid / i_usb3_in_ready | 出/出/出/入，32/4/1/1 位 | 选择的本地缓冲适配层双高交付，不等于主机已经读走。 |

</div>

## 功能实现

核对实际枚举速率、端点使能、复位与链路省电状态。不要把后续 10/20 Gbit/s 或双 lane 的模式当成 USB 3.0 配置。

## 输入组合与预期效果

- 一笔 6 字节载荷在本地 32 位口以 keep=1111、0011 提交；随后由主机读取，核对精确字节数。USB2 回退时按相应速率与端点配置重新验收。

参考：[USB-IF SuperSpeed 代际与速率定义](https://www.usb.org/sites/default/files/usb_3_2_language_product_and_packaging_guidelines_final.pdf)。

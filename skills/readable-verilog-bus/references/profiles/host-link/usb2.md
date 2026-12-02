# USB2 接口设计

## 模块边界

示例 `usb2_ulpi_link` 是 USB 2.0 HS ULPI 的 FPGA link 端，对端是外置 PHY。确认器件时钟模式及供电；内部 UTMI/UTMI+ 和外部 ULPI 使用不同端口。

## 位宽与参数

常见单沿 ULPI 为 8 位 DATA、60 MHz CLK，DIR/NXT/STP 各 1 位；480 Mbit/s HS 信令由 PHY 产生。D+/D− 是差分线对，不是 2 位并行端口。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_usb2_ulpi_clk / i_usb2_ulpi_dir / i_usb2_ulpi_nxt | 输入，各 1 位 | 本例 PHY 供时钟；DIR 高时由 PHY 占用 DATA，NXT 含义依传输方向。 |
| io_usb2_ulpi_data | 双向，8 位 | 在顶层 I/O 处理三态和换向；接收时区分 RX CMD 和数据。 |
| o_usb2_ulpi_stp | 输出，1 位 | 依 ULPI 时序终止发送或相应操作。 |

</div>

## 功能实现

link 端分别实现 PHY 寄存器事务、收发和周转。DIR 切换时留出规定周转周期；DIR=1 时 FPGA 不驱动。链路层控制器另外负责 USB 包、重试与端点状态。

## 输入组合与预期效果

- TX 中 PHY 拉低 NXT：保持当前待接受字节，待接收后再推进。
- RX 时在周转结束后区分 NXT=0 的状态命令与 NXT=1 的数据，不能把状态字送作用户载荷。

参考：[USB-IF 文档库](https://www.usb.org/documents)；ULPI 时序以选定 PHY 手册为准。

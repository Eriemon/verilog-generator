# USB 接口设计

## 模块边界

示例 `usb_device_ep_adapter` 位于 USB Device 控制器和用户逻辑之间。先定 Host/Device、USB 代际/实际速率、端点编号、传输类型及控制器或 PHY 型号。IN/OUT 始终以 USB Host 为参照。

## 位宽与参数

示例本地端点缓冲为 `C_EP_DATA_BITS=8` 位，可按控制器更换为 16/32 位并定义字节掩码。端点最大包长取速率、类型和描述符；它与用户数据线宽独立。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_usb_ep_clk / i_usb_configured | 输入，各 1 位 | 用户域上升沿，高表示选定配置有效。 |
| i_usb_out_valid / i_usb_out_data / o_usb_out_ready | 入/入/出，1/C_EP_DATA_BITS/1 位 | 示例本地 OUT 缓冲双高时取走从主机收到的数据。 |
| o_usb_in_valid / o_usb_in_data / i_usb_in_ready | 出/出/入，1/C_EP_DATA_BITS/1 位 | 示例本地 IN 缓冲双高时接收待发数据。 |

</div>

## 功能实现

设备枚举与 EP0 控制请求交由控制器或固件。按端点协议处理短包、零长度包、暂停和复位。数据先入本地队列，何时在线上完成仍由 USB 主机调度。

## 输入组合与预期效果

- 主机发 OUT 后下游暂停：本地缓冲按约定保持字节，不重复交付。
- 一笔应用消息可跨多个 USB 包；用长度或协议头划分消息，验证短包与复位时的残留清理。

参考：[USB-IF 规范库](https://www.usb.org/documents)。

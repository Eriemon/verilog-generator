# USB3 接口设计

## 模块边界

示例 `usb3_bulk_in_source` 对接已实现 SuperSpeed 协议的 Device 控制器。说明是端点侧、本地并口还是 PIPE/串行侧；分别记录 Gen、lane、链路状态与端点能力。

## 位宽与参数

示例本地缓冲 `C_DATA_BITS=32`、每字节选通一位即 4 位，支持的增宽由控制器决定。SuperSpeed Gen1 与更高速率/双 lane 配置单独说明，不能以用户并口宽度替代线上配置。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_usb3_user_clk / i_usb3_ep_enabled | 输入，各 1 位 | 用户域、端点使能状态。 |
| o_usb3_in_data / o_usb3_in_keep | 输出，C_DATA_BITS / (C_DATA_BITS/8) 位 | 本地包装示例；末拍有效字节由 keep 确定。 |
| o_usb3_in_valid / i_usb3_in_ready / o_usb3_in_last | 出/入/出，各 1 位 | 用户口握手时入队；last 在此包装中表示提交的缓冲末拍。 |

</div>

## 功能实现

端点缓冲按实际接受的字节数计数；链路训练、链路层重试和低功耗状态由所选控制器/PHY 管理。明确定义断连或重新配置时丢弃哪些未提交数据。

## 输入组合与预期效果

- 提交 6 字节：32 位本地口两拍 keep 分别为 1111、0011；第二拍停顿时保持 data/keep/last。
- 端点已入队而主机未读：不得报告主机已接收；检查主机读回数据。

参考：[USB-IF USB 3.2](https://usb.org/usb-32)。

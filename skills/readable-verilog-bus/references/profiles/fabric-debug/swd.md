# SWD 接口设计

## 模块边界

示例 swd_target_port 面向已授权调试的 RTL/器件验证。确认 target Debug Port 版本、复位与可选 trace 引脚。

## 位宽与参数

SWCLK 与 SWDIO 各 1 位；标准数据传输 32 位伴随奇偶校验，应答字段 3 位。SWO 是可选独立 trace 输出。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_swd_swclk / io_swd_swdio | 入/双向，各 1 位 | host 产生时钟；在 turnaround 期间交接驱动。 |
| o_swd_drive_enable | 本地输出，1 位 | 仅 target 拥有 SWDIO 的阶段打开 I/O 输出。 |

</div>

## 功能实现

区分 DP/AP、读写、ACK=OK/WAIT/FAULT 以及 AP posted read 的返回语义。读数据 parity 与请求 parity 分别核对。

## 输入组合与预期效果

- target 回 WAIT 后本例 host 按既定重试策略保留同一请求；读换向时检查双方不会同时驱动。

参考：[Arm 低引脚数调试接口](https://developer.arm.com/-/media/Arm%20Developer%20Community/PDF/Low_Pin-Count_Debug_Interfaces_for_Multi-device_Systems.pdf)。

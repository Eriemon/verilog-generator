# Aurora 接口设计

## 模块边界

示例 aurora_port 连接 AMD Aurora 软核的用户侧。它提供串行链路传输，应用层消息边界、缓存和可选流控仍要约定。

## 位宽与参数

物理每 lane 每方向一对差分，用户 DATA 位宽及 lane 数由核配置决定；例为 64 位即 8 字节/拍。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_aurora_user_clk / i_aurora_channel_up | 输入，各 1 位 | 在用户域核实链路可交付状态。 |
| o_aurora_tx_valid / i_aurora_tx_ready / o_aurora_tx_data | 出/入/出，1/1/C_DATA_BITS 位 | 按核配置映射发送用户口。 |
| o_aurora_tx_p / o_aurora_tx_n / i_aurora_rx_p / i_aurora_rx_n | 出/出/入/入，各 C_LANES 位 | 本例双工 GT 链路；单工版本只列实际方向，确认 lane 顺序、极性及参考时钟。 |

</div>

## 功能实现

选择 [8B/10B](aurora-8b10b.md) 或 [64B/66B](aurora-64b66b.md)。核对 RX 是否有本地反压入口，必要时用 FIFO 与核支持的流控。

## 输入组合与预期效果

- 仅 lane_up 而 channel_up 未成立，不向应用承诺传输；断链后按约定丢弃残帧并重新定界。

参考：[AMD Aurora 8B/10B](https://docs.amd.com/r/en-US/pg046-aurora-8b10b/Transmitting-Data) · [Aurora 64B/66B 用户端口](https://docs.amd.com/r/en-US/pg074-aurora-64b66b/User-Interface-Ports)。

# Aurora-64B66B 接口设计

## 模块边界

示例 aurora_bulk_link 使用带帧边界的用户接口；按核版本确认 simplex、lane bonding 和流控选项。

## 位宽与参数

示例每拍 64 位、8 个字节使能。编码效率 64/66，不能把该数值直接当有效载荷吞吐保证。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_aurora_channel_up / i_aurora_rx_valid / i_aurora_rx_data | 输入，1/1/64 位 | 在核用户时钟域接收有效拍。 |
| i_aurora_rx_keep / i_aurora_rx_last | 输入，8/1 位 | 本例 framing 输出在末拍解释实际字节。 |

</div>

## 功能实现

若接收口无法停顿，提前计算缓冲和恢复策略。将硬错、软错、重初始化与应用丢帧分别记录。

## 输入组合与预期效果

- 连续输入中用户消费者停顿，FIFO 在约定容量内须保序；超出容量时按规格报告丢弃，不凭空补帧。

参考：[AMD Aurora 8B/10B](https://docs.amd.com/r/en-US/pg046-aurora-8b10b/Transmitting-Data) · [Aurora 64B/66B 用户端口](https://docs.amd.com/r/en-US/pg074-aurora-64b66b/User-Interface-Ports)。

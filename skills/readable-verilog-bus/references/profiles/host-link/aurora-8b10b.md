# Aurora-8B10B 接口设计

## 模块边界

示例 aurora_framed_tx 使用带帧边界的发送口；端口方向与字节编号依实际生成核。

## 位宽与参数

每 8 位编码为 10 位线字符，编码效率 80%，不含链路控制开销。本地示例 32 位、4 个字节限定。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| o_aurora_tx_data / o_aurora_tx_keep / o_aurora_tx_last | 输出，32/4/1 位 | 所选 framing 口末拍携实际字节数和边界。 |
| o_aurora_tx_valid / i_aurora_tx_ready | 出/入，各 1 位 | 握手才推进应用字节计数。 |

</div>

## 功能实现

记录 IP 的字节顺序和有效字节限制。若核使用不同端口风格，通过包装层明确映射。

## 输入组合与预期效果

- 发送 5 字节需一整拍和一字节尾拍；尾拍遇等待时 LAST 与数据保持，接收端还原同一帧。

参考：[AMD Aurora 8B/10B](https://docs.amd.com/r/en-US/pg046-aurora-8b10b/Transmitting-Data) · [Aurora 64B/66B 用户端口](https://docs.amd.com/r/en-US/pg074-aurora-64b66b/User-Interface-Ports)。

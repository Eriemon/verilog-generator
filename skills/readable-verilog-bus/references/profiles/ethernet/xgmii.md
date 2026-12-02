# XGMII 接口设计

## 模块边界

示例 `xgmii_tx_adapter` 连接 MAC 到 PCS 的并行客户口。下例选择 64 位 SDR、8 个 lane；标准 32 位 DDR 接口有不同的沿与时钟对应关系。

## 位宽与参数

本例 IP 客户口 `C_DATA_BITS=64`，每字节 1 个控制位，故控制宽 `C_DATA_BITS/8=8`。标准 32 位 DDR 是另一种端点边界，控制宽为 4，时钟与沿也须一起切换；集成时选定其中一种。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| i_xgmii_tx_clk | 输入，1 位 | 本例每个上升沿提交八个 lane。 |
| o_xgmii_txd / o_xgmii_tx_ctrl | 输出，64/8 位 | TXC[k]=0 表示 TXD[8*k+:8] 为数据，1 为控制字符。 |
| i_xgmii_rxd / i_xgmii_rx_ctrl | 输入，64/8 位 | 在独立 RX 时钟域按相同 lane 关联解码。 |

</div>

## 功能实现

按配置允许的 lane 插入 START，按最后有效字节位置插入 TERMINATE，剩余 lane 发 IDLE；核对帧间隔处理。

## 输入组合与预期效果

以下片段采用 64 位客户口。按字节 lane 号解释控制位；起始 lane 和 IFG 仍以所选 IP 的对齐约定为准。

<div align="center">

| 输入组合 | 对应功能 | 观察结果 |
|:---:|:---:|:---:|
| lane 2 字节 FD、控制位 0 | 普通数据 | 接收数据 0xFD，帧继续 |
| lane 2 字节 FD、控制位 1，后续 lane 为 IDLE | 终止帧 | 终止前的数据 lane 计入帧；FD 不作为有效载荷 |
| 所有 lane 为 07，控制全为 1 | 空闲链路 | 没有向字节通道提交新帧 |

</div>

- 同一 0xFD 在控制位 1 时为终止字符，在 0 时为普通数据。空闲字八个 lane 各为 0x07 且 TXC=0xFF。

参考：[以太网接口族与厂商端口文档](../ethernet.md)。

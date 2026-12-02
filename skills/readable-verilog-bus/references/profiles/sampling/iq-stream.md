# IQ-Stream 接口设计

## 模块边界

示例 iq_stream_unpack 处理解串或 IP 之后的复样本接口。并行 I/Q、时间交织字和 RF 器件实际引脚是三个不同边界。

## 位宽与参数

本例每分量 12 位二补码，单通道复样本 24 位：`packed[11:0]=I`、`packed[23:12]=Q`。C_CHANNELS 路并行时总宽为 `2*12*C_CHANNELS`，容器若用 16 位需约定符号扩展。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_iq_packed / i_iq_valid | 入 24 位/入 1 位 | 本例单通道上升沿取一对样本。 |
| o_iq_i_sample / o_iq_q_sample / o_iq_valid | 出 12 位 signed/出 12 位 signed/出 1 位 | 同一有效拍对应同一采样时刻。 |

</div>

## 功能实现

先确认通道、分量、字节/位序和是否需要交换或取负 Q。发生溢出时以整对/整组为单位处理，不能只丢其中一个分量。

## 输入组合与预期效果

- packed=0x001FFF 对应 I=−1、Q=+1；下一个样本改为 I=+1、Q=−1，应检出交换和符号扩展错误。

器件侧映射示例见 [ADI AD9361 数字接口与 HDL](https://developer.analog.com/docs/hdl/library/axi_ad9361/)。

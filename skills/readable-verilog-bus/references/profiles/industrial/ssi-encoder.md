# SSI-Encoder 接口设计

## 模块边界

示例 ssi_encoder_reader 在控制器端，经差分收发器送时钟、读返回数据。确认 Gray/二进制、单圈/多圈位数、状态/校验位与帧间暂停。

## 位宽与参数

示例 `C_POS_BITS=18`、串行时钟与数据各 1 位；如有多圈或状态字段则总移位长度另算。并行位置为 `[C_POS_BITS-1:0]`。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| o_ssi_encoder_clk / i_ssi_encoder_data | 出/入，各 1 位 | 以编码器手册规定的更新沿与采样沿接收 MSB-first 数据。 |
| o_ssi_encoder_position / o_ssi_encoder_valid | 出 C_POS_BITS 位/出 1 位 | 完整帧且状态允许时提交。 |

</div>

## 功能实现

按线长、器件速率和传播延迟设置采样裕量。整帧锁存后再做 Gray 转二进制；留出规定位间/帧间时间以恢复下一次独立采样。

## 输入组合与预期效果

- 四位缩短示意：Gray 0110 应还原为二进制 0100；用跨码边界的已知位置检查 MSB 与位数。过短的帧间暂停不能当作独立新位置。

参考：[SICK SSI 接口说明](https://www.sick.com/media/docs/9/79/079/technical_information_ssi_interface_description_en_im0100079.pdf)。

# LVDS-ADC 接口设计

## 模块边界

示例 adc_lvds_rx 从 AD9253 类 ADC 采集，ADC 输出差分时钟及串行数据，FPGA 在专用输入/解串资源上采样。

## 位宽与参数

AD9253 示例 N=14、4 通道，每通道每样本传输 16 位。每通道选 2 条数据 lane 时，C_LANES=8；125 MSPS 时每 lane 为 16×125M/2=1 Gbit/s。每通道使用的 lane 数、每帧位数、填充与 SDR/DDR 由器件寄存器确定。源同步 DDR 所需 lane 位率按每帧实际线上位数计算，不能只用有效位数。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_adc_dco_p / i_adc_dco_n / i_adc_fco_p / i_adc_fco_n | 输入，各 1 位 | DCO 为采样参考；FCO 给出字边界，极性/相位由通道模式确定。 |
| i_adc_data_p / i_adc_data_n | 输入，各 C_LANES 位 | 每个索引对应一对 LVDS，接输入差分原语。 |
| o_adc_samples / o_adc_aligned | 出 4×14 位/出 1 位 | 本例解出同组四通道样本，训练有效后提交。 |

</div>

## 功能实现

按器件测试码进行位滑移、lane 顺序与相位对齐，再启用正常采集；建立输入延迟约束。SPI 配置是控制面，独立于高速样本链路。

## 输入组合与预期效果

- 固定训练码验证字边界，递增码验证有无漏/重样。翻转某一路位序后应定位到该 lane；眼图裕量不能由功能仿真替代。

参考：[AD9253 数据表与接口资料](https://www.analog.com/en/products/ad9253.html)。

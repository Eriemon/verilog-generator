# DSP-Stream 接口设计

## 模块边界

示例 dsp_stream_gain 是定点增益流水级。本页定义项目内部接口；采用 AXI-Stream 或 Avalon-ST 时再选择对应规范，按实际端点映射。

## 位宽与参数

示例输入/系数和输出均 16 位有符号、小数 15 位；乘积为 32 位、小数 30 位。声明乘积、舍入及饱和的中间宽度。每拍通道/样本数增加时，端口宽为样本宽×样本数。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_dsp_stream_clk / i_dsp_stream_valid / o_dsp_stream_ready | 入/入/出，各 1 位 | 上升沿双高接受新样本。 |
| i_dsp_stream_sample / i_dsp_stream_gain | 输入，各 16 位 signed | 在同一接受沿取得配对样本和系数。 |
| o_dsp_stream_sample / o_dsp_stream_valid / i_dsp_stream_ready | 出 16 位 signed/出 1/入 1 位 | 下游停顿时保持输出及状态。 |

</div>

## 功能实现

以接受事件推进流水；固定不可停采样源需要 FIFO、溢出指示或经确认的丢样策略。说明延迟按自然时钟还是有效事件计数。

## 输入组合与预期效果

- 0x4000×0x4000 代表 0.5×0.5，结果应为 0x2000。0x8000×0x8000 的正结果超过可表示上界，饱和模式下输出 0x7FFF。
- 连续有效且下游停顿时，检查同一采样只消耗一次，通道号和溢出标志随拍保持。

以上为项目定点合同示例；若映射到标准流，参见 [AXI-Stream](../amba/axi-stream.md)。

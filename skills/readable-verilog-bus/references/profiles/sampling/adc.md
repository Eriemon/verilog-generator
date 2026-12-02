# ADC 接口设计

## 模块边界

示例 adc_sample_capture 在 FPGA 内接收由转换器或解串 IP 已经对齐的采样字。先确定单通道/多通道、同步采样/复用、编码和流水延迟。模拟输入、基准电压与前端带宽由硬件规格确定。

## 位宽与参数

本例 `C_SAMPLE_BITS=14`（本地逻辑支持 12/14/16），每有效拍一个无符号 offset-binary 码字；输出为同宽二补码。物理 ADC 的 ENOB 不等于端口位宽。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_adc_clk / i_adc_valid | 输入，各 1 位 | 上升沿且 valid 高时采入。连续采样源不一定有 ready。 |
| i_adc_data | 输入，C_SAMPLE_BITS 位 | 所选 profile 的偏移二进制，先确认位对齐。 |
| o_adc_sample / o_adc_sample_valid | 出 C_SAMPLE_BITS 位/出 1 位 | 沿后输出二补码样本及有效标志。 |

</div>

## 功能实现

示例逻辑放在采样字已对齐的一侧。第一次有效采样前数据未定义；下游只在输出有效时消费。低于 2 位的参数配置不属于此示例。

```verilog
module adc_sample_capture #(parameter integer C_SAMPLE_BITS = 14) (
    input  wire                     i_adc_clk,
    input  wire                     i_adc_valid,
    input  wire [C_SAMPLE_BITS-1:0] i_adc_data,
    output reg signed [C_SAMPLE_BITS-1:0] o_adc_sample,
    output reg                      o_adc_sample_valid
);
    always @(posedge i_adc_clk) begin
        o_adc_sample_valid <= i_adc_valid;
        if (i_adc_valid)
            o_adc_sample <= {~i_adc_data[C_SAMPLE_BITS-1], i_adc_data[C_SAMPLE_BITS-2:0]};
    end
endmodule
```

翻转 N 位偏移二进制的最高位可得到同量程的二补码编码。本例空拍保持上次样本并撤销 valid。转换延迟、接口寄存延迟和时间戳起点分别建模；满缓冲时显式规定丢样或停转换。

## 输入组合与预期效果

- 14 位时依次输入 0x0000、0x2000、0x3FFF，应解码为 −8192、0、8191；插入 valid=0 的拍不能新增样本。
- 测试顺序错位时同时检查通道号、采样时刻及有效位，避免把 ADC 固有延迟算作 RTL 少一拍。

参考：[ADI ADC 接口器件示例 AD9253](https://www.analog.com/en/products/ad9253.html)。上述编码与保持策略为本例选择。

图中每格是时钟上升沿间的稳定区间；本格输入在右侧上升沿采入，下一格看到该样本和有效标记。输入码以十六进制、输出以有符号十进制表示。

<div align="center">

![14 位 ADC 码型与有效事件](adc-coding.svg)

</div>

[WaveDrom 源](adc-coding.json)

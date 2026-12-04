# signed-mult-inference

**适用目标**　ehiway/eq6hl45 / dsp。

EQ6HL45 的器件表列有 56 个乘法器。 这是可综合的乘法推断示例。若必须占用硬块，应在对应工具的映射报告核对该实例使用的 DSP 或乘法器数量和时钟级。

## 用途

用可综合的有符号乘法表达一次带使能的定点运算。适合先确定精度和寄存延迟、再用目标工具检查乘法是否映射到硬件乘法器的场合。

## 完整示例

```verilog
module signed_mult_inference_example(
    input wire i_clk,
    input wire i_en,
    input wire [9:0] i_a,
    input wire [9:0] i_b,
    output reg [19:0] o_product
);

    // 使能时在上升沿保存 10 × 10 二补数乘积。
    always @(posedge i_clk) begin
        if (i_en) o_product <= $signed(i_a) * $signed(i_b);
    end
endmodule
```

## 输入与预期

先以 −3 × 7 写入 −21，再撤销使能并改变操作数，结果应保持。恢复使能后检查 −512 × −512 的完整 20 位结果 262144。

![本例时序](signed-mult-inference-timing.svg) · [WaveDrom 源文件](signed-mult-inference-timing.json)

[亿海微器件目录，EQ6HL45 乘法资源](https://www.ehiway.cn/uploads_file/20221027/20221027150428_204.pdf#page=8)

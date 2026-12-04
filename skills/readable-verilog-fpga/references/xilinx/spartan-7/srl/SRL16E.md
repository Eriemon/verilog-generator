# SRL16E

**适用目标**　xilinx/spartan-7 / srl。

SliceM LUT 配成 1～16 级可选延迟。深度等于 i_tap + 1，输出组合选级，CE 只控制移位。

## 用途

用一个 LUT 保存串行采样的历史值，并按地址选取延迟抽头。适合流水线对齐或可调位延迟，以使能沿的数量计算延迟。

## 完整示例

```verilog
module srl16e_example(
    input wire i_clk,
    input wire i_enable,
    input wire i_data,
    input wire [3:0] i_tap,
    output wire o_sample
);

    SRL16E #(
        .INIT(16'h0000)                     // 参数，上电时 16 个存储位均为零。
    )u_core(
        .A0(i_tap[0]),                      // 1 位，抽头地址第 0 位。
        .A1(i_tap[1]),                      // 1 位，抽头地址第 1 位。
        .A2(i_tap[2]),                      // 1 位，抽头地址第 2 位。
        .A3(i_tap[3]),                      // 1 位，抽头地址第 3 位。
        .CE(i_enable),                      // 1 位，高时在上升沿推进一级。
        .CLK(i_clk),                        // 1 位，移位时钟。
        .D(i_data),                         // 1 位，进入第一级的数据。
        .Q(o_sample)                        // 1 位，由地址选择的级输出。
    );
endmodule
```

## 输入与预期

i_tap=1，连续送入 1、0，第二个有效沿后 Q 为 1；随后 CE 拉低，Q 保持。

![本例时序](srl16e-timing.svg) · [WaveDrom 源文件](srl16e-timing.json)

[AMD UG953 · SRL16E](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/SRL16E)

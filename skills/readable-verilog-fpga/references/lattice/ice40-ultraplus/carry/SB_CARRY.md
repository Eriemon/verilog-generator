# SB_CARRY

**适用目标**　lattice/ice40-ultraplus / carry。

iCE40 的专用进位单元。CO 是三输入多数函数；本位和可由相邻 LUT 的异或逻辑产生。

## 用途

产生一位加法的进位并接入 iCE40 专用进位链。适合拼接宽加法器；本位和由相邻逻辑另行计算。

## 完整示例

```verilog
module sb_carry_example(
    input wire i_a,
    input wire i_b,
    input wire i_cin,
    output wire o_cout
);

    SB_CARRY u_core(
        .I0(i_a),                           // 1 位，本位被加数。
        .I1(i_b),                           // 1 位，本位加数。
        .CI(i_cin),                         // 1 位，前一级进位。
        .CO(o_cout)                         // 1 位，三个输入中至少两个为 1 时产生进位。
    );
endmodule
```

## 输入与预期

输入 100、101、110 时 CO 应为 0、1、1。测完整进位链时在低位翻转 CI，核对高位传播。

![本例时序](sb_carry-timing.svg) · [WaveDrom 源文件](sb_carry-timing.json)

[Lattice SiliconBlue Technology Library，SB_CARRY](https://www.latticesemi.com/-/media/LatticeSemi/Documents/TechnicalBriefs/SBTICETechnologyLibrary201612.ashx?document_id=51997)

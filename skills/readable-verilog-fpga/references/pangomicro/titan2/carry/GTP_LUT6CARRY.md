# GTP_LUT6CARRY

**适用目标**　Pango Titan2 / carry。

一位全加器。INIT 低半表产生 A XOR B，高半表产生其反相。CIN 选择两张表得到和；若 A XOR B 为 1 则传递 CIN，否则进位取 A。

## 用途

在一个逻辑单元内同时计算本位和与传给高位的进位。适合构造级联加法器，或在技术映射网表中检查 LUT 真值表和专用进位路径的配合。

## 完整例化

```verilog
module gtp_lut6carry_example(
    output wire o_carry,
    output wire o_sum,
    input wire i_cin,
    input wire i_a,
    input wire i_b
);

    GTP_LUT6CARRY #(
        .INIT(64'h9999_9999_6666_6666),   // 参数，低半表异或，高半表同或。
        .I5_TO_CARRY("TRUE"),             // 参数，I5 提供非传播时的进位值。
        .I5_TO_LUT("FALSE")               // 参数，使用 CIN 决定 Z 取低表或高表。
    )u_core(
        .COUT(o_carry),                   // 1 位，送到下一位的进位。
        .Z(o_sum),                        // 1 位，本位和。
        .CIN(i_cin),                      // 1 位，来自低一位的进位。
        .I0(i_a),                         // 1 位，加数 A。
        .I1(i_b),                         // 1 位，加数 B。
        .I2(1'b0),                        // 1 位，本位加法未用的地址位。
        .I3(1'b0),                        // 1 位，本位加法未用的地址位。
        .I4(1'b0),                        // 1 位，本位加法未用的地址位。
        .I5(i_a)                          // 1 位，两输入相等时作为本位产生的进位。
    );
endmodule
```

## 输入与预期

枚举 A、B、CIN 的 8 种组合，将 {o_carry,o_sum} 与两位无符号加法结果比较。

![本例时序](gtp_lut6carry-timing.svg) · [时序图源文件](gtp_lut6carry-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_LUT6CARRY.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

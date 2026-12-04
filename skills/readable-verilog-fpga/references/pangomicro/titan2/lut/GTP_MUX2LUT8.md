# GTP_MUX2LUT8

**适用目标**　Pango Titan2 / lut。

宽 LUT 的末级选择器。两个数据输入接下一级宽度的两张真值表输出，S 接逻辑地址最高位。

## 用途

合并两张 7 输入真值表的输出，由第 8 个输入选择高半表或低半表。适合实现输入数超出单张子表容量的宽组合函数。

## 完整例化

```verilog
module gtp_mux2lut8_example(
    output wire o_value,
    input wire i_low,
    input wire i_high,
    input wire i_sel
);

    GTP_MUX2LUT8 u_core(
        .Z(o_value),                      // 1 位，已选择的查表结果。
        .I0(i_low),                       // 1 位，低半表结果。
        .I1(i_high),                      // 1 位，高半表结果。
        .S(i_sel)                         // 1 位，地址最高位，1 选择 I1。
    );
endmodule
```

## 输入与预期

令两路输入分别为 0 和 1，改变选择位时应依次观察到各自的稳定电平。

![本例时序](gtp_mux2lut8-timing.svg) · [时序图源文件](gtp_mux2lut8-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_MUX2LUT8.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

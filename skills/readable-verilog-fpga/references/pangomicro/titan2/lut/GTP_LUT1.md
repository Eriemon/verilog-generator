# GTP_LUT1

**适用目标**　Pango Titan2 / lut。

一输入 LUT 配成同相缓冲，INIT[1:0] = 10。

## 用途

用 INIT 真值表实现一个最多依赖 1 个输入的组合函数。适合对单根控制信号做同相或反相映射，检查工具如何实现信号极性。

## 完整例化

```verilog
module gtp_lut1_example(
    output wire o_hit,
    input wire i_key
);

    GTP_LUT1 #(
        .INIT(2'b10)                      // 参数，输入 1 选高位，输入 0 选低位。
    )u_core(
        .Z(o_hit),                        // 1 位，译码结果。
        .I0(i_key)                        // 1 位，真值表地址。
    );
endmodule
```

## 输入与预期

输入 0、1、0 时输出 0、1、0。

![本例时序](gtp_lut1-timing.svg) · [时序图源文件](gtp_lut1-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_LUT1.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

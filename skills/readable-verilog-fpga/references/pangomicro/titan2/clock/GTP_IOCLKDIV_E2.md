# GTP_IOCLKDIV_E2

**适用目标**　Pango Titan2 / clock。

专用于 I/O 路径的整数分频器。

## 用途

从 I/O 高速时钟产生同源的低速字时钟。适合串并接口每收发固定数量的位后，由并行逻辑处理一个完整字。

## 完整例化

```verilog
module gtp_ioclkdiv_e2_example(
    output wire o_clk_div,
    input wire i_clk,
    input wire i_reset_n
);

    GTP_IOCLKDIV_E2 #(
        .DIV_FACTOR("2")                  // 参数，每两个输入周期输出一个周期。
    )u_core(
        .CLKDIVOUT(o_clk_div),            // 1 位，供 I/O 字时钟域使用。
        .CLKIN(i_clk),                    // 1 位，来自可达时钟源。
        .RST_N(i_reset_n),                // 1 位，低有效分频复位。
        .CE(1'b1)                         // 1 位，持续分频。
    );
endmodule
```

## 输入与预期

复位释放并进入稳态后，相邻两个输出上升沿之间应有两个输入周期。图示稳态频率比。

![本例时序](gtp_ioclkdiv_e2-timing.svg) · [时序图源文件](gtp_ioclkdiv_e2-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_IOCLKDIV_E2.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

# GTP_IDDR_E1

**适用目标**　Pango Titan2 / ddio。

采用 OPPOSITE_EDGE 的单线双沿通路；两个位槽分别使用高速时钟的两个边沿。

## 用途

在输入时钟的上升沿和下降沿各捕获一位，把两个位槽交给内部并行逻辑。适合源同步 DDR 接口的输入采样。

## 完整例化

```verilog
module gtp_iddr_e1_example(
    output wire o_rise,
    output wire o_fall,
    input wire i_serial,
    input wire i_clk,
    input wire i_reset
);

    GTP_IDDR_E1 #(
        .IDDR_MODE("OPPOSITE_EDGE"),      // 参数，分别在对应边沿采样。
        .RS_TYPE("ASYNC_RESET")           // 参数，RS 拉高时异步清零。
    )u_core(
        .Q0(o_rise),                      // 1 位，上升沿采样值。
        .Q1(o_fall),                      // 1 位，下降沿采样值。
        .D(i_serial),                     // 1 位，在两个时钟沿前建立。
        .CLK(i_clk),                      // 1 位，上升沿、下降沿分别处理一个位槽。
        .CE(1'b1),                        // 1 位，持续采样。
        .RS(i_reset)                      // 1 位，高有效异步清零。
    );
endmodule
```

## 输入与预期

退出复位后，连续四个边沿前送 1、0、0、1。分别在相应边沿后检查 Q0 和 Q1；图中 x 表示忽略首个下降沿前的旧值。

![本例时序](gtp_iddr_e1-timing.svg) · [时序图源文件](gtp_iddr_e1-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_IDDR_E1.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

# GTP_ODDR_E1

**适用目标**　Pango Titan2 / ddio。

采用 OPPOSITE_EDGE 的单线双沿通路；两个位槽分别使用高速时钟的两个边沿。

## 用途

把一个周期内的两个并行数据位分别送到输出时钟的两个边沿。适合源同步 DDR 发送端，需要在一根数据线上每周期传两位。

## 完整例化

```verilog
module gtp_oddr_e1_example(
    output wire o_serial,
    input wire i_rise,
    input wire i_fall,
    input wire i_clk,
    input wire i_reset
);

    GTP_ODDR_E1 #(
        .ODDR_MODE("OPPOSITE_EDGE"),      // 参数，分别在对应边沿采样。
        .RS_TYPE("ASYNC_RESET")           // 参数，RS 拉高时异步清零。
    )u_core(
        .Q(o_serial),                     // 1 位，单线双沿输出。
        .D0(i_rise),                      // 1 位，上升沿发出的位。
        .D1(i_fall),                      // 1 位，下降沿发出的位。
        .CLK(i_clk),                      // 1 位，上升沿、下降沿分别处理一个位槽。
        .CE(1'b1),                        // 1 位，持续采样。
        .RS(i_reset)                      // 1 位，高有效异步清零。
    );
endmodule
```

## 输入与预期

退出复位，D0 保持 1、D1 保持 0。稳态下 Q 在每次上升沿后为 1、下降沿后为 0。

![本例时序](gtp_oddr_e1-timing.svg) · [时序图源文件](gtp_oddr_e1-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_ODDR_E1.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

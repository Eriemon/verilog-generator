# OSERDES2 · 4:1 SDR 输出

**适用目标**　xilinx / Spartan-6。四路并行位随专用 IOCE 选通进入高速发送通路。这里是单向、非训练、无扩宽的实例。

## 用途

在字时钟沿装入并行数据，再按高速时钟逐位送到输出管脚。适合源同步发送链路，让内部逻辑每次提供一个字，并由专用 I/O 电路完成位级发送。

## 参数与连接

数据在对应并行采样沿前稳定。

```verilog
module oserdes2_example(
    input wire io_clk,
    input wire word_clk,
    input wire serdes_strobe,
    input wire reset,
    input wire [3:0] tx_word,
    output wire serial_out
);

    // 数据在对应并行采样沿前稳定。
    OSERDES2 #(
        .DATA_WIDTH(4),        // 参数，每个字发送 4 位。
        .DATA_RATE_OQ("SDR"),  // 参数，使用单沿串化。
        .DATA_RATE_OT("SDR"),  // 参数，三态路径配置相同模式。
        .SERDES_MODE("NONE")   // 参数，单独一个单元完成本例宽度。
    )u_core(
        .CLK0(io_clk),         // 1 位，高速 I/O 时钟，SDR 每个有效沿传一位。
        .CLK1(1'b0),           // 1 位，本 SDR 配置只用 CLK0。
        .CLKDIV(word_clk),     // 1 位，四分频并行字钟。
        .IOCE(serdes_strobe),  // 1 位，连接专用时钟网络的 SERDESSTROBE，给出成字节拍。
        .RST(reset),           // 1 位，高有效复位，两个时钟稳定后释放。
        .OCE(1'b1),            // 1 位，连续发送数据字。
        .D1(tx_word[0]),       // 1 位，并行第 0 位绑定 D1。
        .D2(tx_word[1]),       // 1 位，并行第 1 位绑定 D2。
        .D3(tx_word[2]),       // 1 位，并行第 2 位绑定 D3。
        .D4(tx_word[3]),       // 1 位，并行第 3 位绑定 D4。
        .T1(1'b0),             // 1 位，单向输出持续驱动，不发三态序列。
        .T2(1'b0),             // 1 位，单向输出持续驱动，不发三态序列。
        .T3(1'b0),             // 1 位，单向输出持续驱动，不发三态序列。
        .T4(1'b0),             // 1 位，单向输出持续驱动，不发三态序列。
        .TCE(1'b1),            // 1 位，三态通路使能固定有效。
        .TRAIN(1'b0),          // 1 位，发送业务数据，未选择训练模式。
        .SHIFTIN1(1'b0),       // 1 位，本例无外部宽度级联。
        .SHIFTIN2(1'b0),       // 1 位，本例无外部宽度级联。
        .SHIFTIN3(1'b0),       // 1 位，本例无外部宽度级联。
        .SHIFTIN4(1'b0),       // 1 位，本例无外部宽度级联。
        .OQ(serial_out),       // 1 位，发送结果连接输出缓冲。
        .TQ()                  // 1 位，单向口不用输出三态控制。
    );
endmodule
```

## 采样与边界

比较输入字与线上数据前先确定从 IOCE 到首个有效位的流水关系。

## 输入与预期

![本例时序](oserdes2-timing.svg)

[WaveDrom 源文件](oserdes2-timing.json)

字界已对齐。先传全零字，再传全一字，每格是一个串行位槽；字装载至线路的流水延迟未画入。

用逐位移动的 1 标记字界和位序，随后发送 D、2；若两个字拼接错误，优先核对 IOCE 相位和一字四个采样沿。

[ISE UG615 · Spartan-6 SERDES](https://docs.amd.com/api/khub/documents/vQtlI_b91BnfgS4vomaVZg/content#page=136)

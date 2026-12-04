# GTP_OSERDES · OSER4 并串发送

**适用目标**　pangomicro / Logos。第一代 Logos，8 位 DI 的低四位决定 4:1 并行载荷。本例单向驱动，串行输出经选定的输出缓冲送到管脚。

## 用途

在字时钟沿装入并行数据，再按高速时钟逐位送到输出管脚。适合源同步发送链路，让内部逻辑每次提供一个字，并由专用 I/O 电路完成位级发送。

## 参数与连接

SERCLK 与 RCLK 的频率比为 2:1。

```verilog
module gtp_oserdes_example(
    input wire [3:0] tx_word,
    input wire fast_clk,
    input wire word_clk,
    input wire reset,
    output wire serial_out
);

    // SERCLK 与 RCLK 的频率比为 2:1。
    GTP_OSERDES #(
        .OSERDES_MODE("OSER4")   // 参数，普通 4:1 DDR 发送，无存储接口训练。
    )u_core(
        .DI({4'b0, tx_word}),  // 8 位，输入低四位为并行字，高四位固定为零。
        .TI(4'b0000),          // 4 位，单向数据引脚无需动态三态控制。
        .RCLK(word_clk),       // 1 位，低速字时钟装入 tx_word。
        .SERCLK(fast_clk),     // 1 位，普通 4:1 模式用高速串化时钟。
        .OCLK(fast_clk),       // 1 位，本例连接同源高速钟；存储模式的专用相位应另配。
        .RST(reset),           // 1 位，高有效本地复位。
        .DO(serial_out),       // 1 位，串行数据送输出缓冲。
        .TQ()                  // 1 位，本例不消费串行三态控制，输出留空。
    );
endmodule
```

## 采样与边界

与 GTP_ISERDES 配对时，按位槽确定接收端 DO[7:4] 的总线接线，再确定训练完成后何时放行 valid。

## 输入与预期

![本例时序](gtp_oserdes-timing.svg)

[WaveDrom 源文件](gtp_oserdes-timing.json)

字界已对齐。先传全零字，再传全一字，每格是一个串行位槽；字装载至线路的流水延迟未画入。

先发送全 0、全 1 验证有效输出位，再交替传 4’hD 和 4’h2。按约定的 LSB-first，串行位槽分别为 1,0,1,1 和 0,1,0,0。复位释放后以训练字确定字边界及流水延迟，再逐字对照两组不同的字。

[Logos IO GTP 指南](https://pangomicro.com/en/uploads/41390768_1711095922.pdf#page=179)

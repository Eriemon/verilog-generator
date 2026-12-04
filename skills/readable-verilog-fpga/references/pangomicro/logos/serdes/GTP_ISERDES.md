# GTP_ISERDES · IDES4 输入串并转换

**适用目标**　pangomicro / Logos。第一代 Logos 的普通源同步 1:4 DDR 接收配置。DO 为 8 位总线，本模式使用 DO[7:4]，DO[3:0] 不作为本字载荷。

## 用途

在 I/O 侧用高速采样时钟接收一条串行数据线，再在字时钟域输出多个并行位。适合有转发时钟的接收接口；使用并行字前要确认采样相位、位序和字边界。

## 参数与连接

字时钟与高速时钟同源，高速钟为字钟的两倍。

```verilog
module gtp_iserdes_example(
    input wire serial_in,
    input wire fast_clk,
    input wire word_clk,
    input wire reset,
    output wire [7:0] rx_bus
);

    // 字时钟与高速时钟同源，高速钟为字钟的两倍。
    GTP_ISERDES #(
        .ISERDES_MODE("IDES4")   // 参数，选普通输入的 1:4 DDR 解串。
    )u_core(
        .DI(serial_in),     // 1 位，来自输入缓冲的单比特数据。
        .DESCLK(fast_clk),  // 1 位，普通 IDES4 解串用高速时钟。
        .ICLK(fast_clk),    // 1 位，连接同源的输入采样时钟。
        .RCLK(word_clk),    // 1 位，并行字在字时钟域输出。
        .WADDR(3'b000),     // 3 位，普通模式不用存储接口写地址。
        .RADDR(3'b000),     // 3 位，普通模式不用存储接口读地址。
        .RST(reset),        // 1 位，高有效本地复位。
        .DO(rx_bus)         // 8 位，8 位物理输出；本模式取高四位。
    );
endmodule
```

## 采样与边界

不得把高四位的第一个有效总线值默认视为已经对齐。若采样边沿在发送端翻转处，先通过相位/延迟将采样沿移至数据眼中心。

## 输入与预期

![本例时序](gtp_iserdes-timing.svg)

[WaveDrom 源文件](gtp_iserdes-timing.json)

字界已对齐。先传全零字，再传全一字，每格是一个串行位槽；字装载至线路的流水延迟未画入。

先发送全 0、全 1 验证有效输出位，再交替传 4’hD 和 4’h2。按约定的 LSB-first，串行位槽分别为 1,0,1,1 和 0,1,0,0。复位释放后以训练字确定字边界及流水延迟，再逐字对照两组不同的字。

[Logos IO GTP 指南](https://pangomicro.com/en/uploads/41390768_1711095922.pdf#page=179)

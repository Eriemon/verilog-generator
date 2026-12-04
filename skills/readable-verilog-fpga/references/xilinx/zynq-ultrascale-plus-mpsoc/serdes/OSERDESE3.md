# OSERDESE3 · 8:1 DDR 单向输出

**适用目标**　xilinx / Zynq UltraScale+ MPSoC。同一并行字八位从 D[7:0] 进入，一路高速 OQ 输出。例使用同源高速和四分频时钟。

## 用途

在字时钟沿装入并行数据，再按高速时钟逐位送到输出管脚。适合源同步发送链路，让内部逻辑每次提供一个字，并由专用 I/O 电路完成位级发送。

## 参数与连接

关闭动态三态，使用数据输出通路。

```verilog
module oserdese3_example(
    input wire bit_clk,
    input wire word_clk,
    input wire [7:0] tx_byte,
    input wire reset,
    output wire serial_out
);

    // 关闭动态三态，使用数据输出通路。
    OSERDESE3 #(
        .DATA_WIDTH(8),                  // 参数，每个字钟发送八个串行位。
        .SIM_DEVICE("ULTRASCALE_PLUS")   // 参数，选择与目标架构一致的功能模型。
    )u_core(
        .CLK(bit_clk),      // 1 位，高速 DDR 发送钟。
        .CLKDIV(word_clk),  // 1 位，并行字时钟。
        .D(tx_byte),        // 8 位，8 位发送字，按外部协议安排位槽。
        .RST(reset),        // 1 位，高有效复位，稳定时钟后释放。
        .T(1'b0),           // 1 位，本例单向发送，三态输入固定不释放。
        .OQ(serial_out),    // 1 位，串行输出接 I/O 缓冲。
        .T_OUT()            // 1 位，单向缓冲不使用输出三态控制。
    );
endmodule
```

## 采样与边界

CLKDIV 每个有效采样点备好完整字；采用正常串化模式时 D[0] 先行。不要使用普通门控逻辑拼出高速钟。

## 输入与预期

![本例时序](oserdese3-timing.svg)

[WaveDrom 源文件](oserdese3-timing.json)

字界已对齐。先传全零字，再传全一字，每格是一个串行位槽；字装载至线路的流水延迟未画入。

发送 8’h53 后紧跟 8’hA6，第一字应为 1、1、0、0、1、0、1、0。结合接收侧训练确定出字延迟，再连续检查两字边界。

[UG974 OSERDESE3](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries/OSERDESE3)

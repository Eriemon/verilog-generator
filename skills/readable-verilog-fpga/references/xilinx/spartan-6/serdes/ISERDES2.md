# ISERDES2 · 带 IOCE 字选通的 1:4 SDR 接收

**适用目标**　xilinx / Spartan-6。使用 Spartan-6 单单元 NETWORKING 配置。IOCE 的相位由 I/O 时钟缓冲生成；不能直接套用后继器件的 CLKDIV-only 接线。

## 用途

在 I/O 侧用高速采样时钟接收一条串行数据线，再在字时钟域输出多个并行位。适合有转发时钟的接收接口；使用并行字前要确认采样相位、位序和字边界。

## 参数与连接

取单沿 1:4，采样和封装字用同一组派生时钟。

```verilog
module iserdes2_example(
    input wire io_clk,
    input wire word_clk,
    input wire serdes_strobe,
    input wire reset,
    input wire serial_in,
    output wire [3:0] rx_raw
);

    // 取单沿 1:4，采样和封装字用同一组派生时钟。
    ISERDES2 #(
        .DATA_WIDTH(4),                 // 参数，四位合并为一个并行字。
        .DATA_RATE("SDR"),              // 参数，单边沿采样。
        .SERDES_MODE("NONE"),           // 参数，四位独立工作，不跨单元级联。
        .INTERFACE_TYPE("NETWORKING")   // 参数，选择通用源同步接收路径。
    )u_core(
        .CLK0(io_clk),         // 1 位，高速 I/O 时钟，SDR 每个有效沿传一位。
        .CLK1(1'b0),           // 1 位，本 SDR 配置只用 CLK0。
        .CLKDIV(word_clk),     // 1 位，四分频并行字钟。
        .IOCE(serdes_strobe),  // 1 位，连接专用时钟网络的 SERDESSTROBE，给出成字节拍。
        .RST(reset),           // 1 位，高有效复位，两个时钟稳定后释放。
        .D(serial_in),         // 1 位，从输入缓冲进入解串器。
        .CE0(1'b1),            // 1 位，允许连续采样。
        .BITSLIP(1'b0),        // 1 位，沿用默认关闭位滑，静态字界需训练确认。
        .SHIFTIN(1'b0),        // 1 位，未接扩宽级联。
        .Q1(rx_raw[0]),        // 1 位，并行物理引脚 Q1；经训练确认位序。
        .Q2(rx_raw[1]),        // 1 位，并行物理引脚 Q2；经训练确认位序。
        .Q3(rx_raw[2]),        // 1 位，并行物理引脚 Q3；经训练确认位序。
        .Q4(rx_raw[3])         // 1 位，并行物理引脚 Q4；经训练确认位序。
    );
endmodule
```

## 采样与边界

CLK0/SERDESSTROBE/字钟的相对位置影响字界；不同 FPGA 代的 bitslip 和时钟接口各自配置。

## 输入与预期

![本例时序](iserdes2-timing.svg)

[WaveDrom 源文件](iserdes2-timing.json)

字界已对齐。先传全零字，再传全一字，每格是一个串行位槽；字装载至线路的流水延迟未画入。

先将连续四位都驱动 0 或 1 检查有效位，再用 0001、0010、0100、1000 循环确定线路位槽。最后验证非对称字流跨字连续接收。

[ISE UG615 · Spartan-6 SERDES](https://docs.amd.com/api/khub/documents/vQtlI_b91BnfgS4vomaVZg/content#page=136)

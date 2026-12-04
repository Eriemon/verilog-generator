# XPM_CDC_PULSE · 跨域事件脉冲与最小间隔

**适用目标**　xilinx / Zynq UltraScale+ MPSoC。一次源域上升沿事件在目的域形成一个时钟周期的脉冲。例配三个同步级，并寄存输出。

## 用途

将源时钟域的一次事件变成目的域可采样的单拍脉冲。适合计数触发或完成通知，连续事件间隔须满足该宏的要求。

## 参数与连接

两个域都使用高有效复位。

```verilog
module xpm_cdc_pulse_example(
    input wire src_clk,
    input wire src_reset,
    input wire event_pulse,
    input wire dst_clk,
    input wire dst_reset,
    output wire dst_event
);

    // 两个域都使用高有效复位。
    xpm_cdc_pulse #(
        .DEST_SYNC_FF(3),    // 参数，目的域同步级数。
        .REG_OUTPUT(1),      // 参数，寄存目的脉冲，延迟计入该寄存级。
        .RST_USED(1),        // 参数，源、目的两侧均启用复位。
        .SIM_ASSERT_CHK(1)   // 参数，启用仿真使用检查。
    )u_core(
        .src_clk(src_clk),        // 1 位，源域事件时钟。
        .src_rst(src_reset),      // 1 位，源域复位，与目的复位共同覆盖清除窗口。
        .src_pulse(event_pulse),  // 1 位，源域上升沿发起一次事件。
        .dest_clk(dst_clk),       // 1 位，目的域时钟。
        .dest_rst(dst_reset),     // 1 位，目的域高有效复位。
        .dest_pulse(dst_event)    // 1 位，目的域单周期事件。
    );
endmodule
```

## 采样与边界

从前一源脉冲下降沿到下一脉冲上升沿，至少间隔 2×max(Tsrc,Tdst)。启用复位时两侧同时有效至少 (DEST_SYNC_FF+2)×Tdst+2×Tsrc。高事件率改用计数握手或 FIFO。

## 输入与预期

![本例时序](xpm_cdc_pulse-timing.svg)

[WaveDrom 源文件](xpm_cdc_pulse-timing.json)

一次源脉冲同步后在目的域产生单拍脉冲。相邻事件间隔依时钟相位而定。

Tsrc=10 ns、Tdst=14 ns 时，低电平间隔至少 28 ns，复位共同覆盖至少 90 ns。间隔 40 ns 发两次，遍历两个不同起始相位，目的端应观察到两个独立的一拍脉冲。

[AMD 7 系列 XPM 库](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/Xilinx-Parameterized-Macros) · [AMD Versal AI Core XPM 库](https://docs.amd.com/r/en-US/ug1353-versal-architecture-ai-libraries/Xilinx-Parameterized-Macros) · [宏参数与端口](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries/XPM_CDC_PULSE)

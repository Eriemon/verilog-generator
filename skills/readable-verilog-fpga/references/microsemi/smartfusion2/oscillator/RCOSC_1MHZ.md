# RCOSC_1MHZ

**适用目标**　microsemi/smartfusion2 / oscillator。

1 MHz 标称内部 RC 时钟。配套的 FAB 宏完成振荡器到 fabric 的连接，用户模块无需板级输入时钟。

## 用途

将片内标称 1 MHz 的 RC 时钟经配套 FAB 宏送给逻辑。适合低速管理、启动计数等能容忍 RC 频率偏差的功能。

## 完整示例

```verilog
module rcosc_1mhz_example(
    output wire o_clk
);

    wire osc_raw;

    RCOSC_1MHZ u_rc(
        .CLKOUT(osc_raw)                    // 1 位，低频 RC 振荡器的专用输出。
    );

    RCOSC_1MHZ_FAB u_fabric(
        .A(osc_raw),                        // 1 位，直接连接振荡器的专用输出。
        .CLKOUT(o_clk)                      // 1 位，进入 fabric 供逻辑使用。
    );
endmodule
```

## 输入与预期

在振荡器进入稳态后统计多个 o_clk 周期，按器件数据手册核对频率容差。下图仅示意连续脉冲。

![本例时序](rcosc_1mhz-timing.svg) · [WaveDrom 源文件](rcosc_1mhz-timing.json)

[Microchip SmartFusion2 / IGLOO2 Macro Library Guide，RCOSC_1MHZ 与 FAB 宏](https://ww1.microchip.com/downloads/aemdocuments/documents/fpga/core-docs/Libero/2021_1/Tool/sf2_mlg.pdf#page=65)

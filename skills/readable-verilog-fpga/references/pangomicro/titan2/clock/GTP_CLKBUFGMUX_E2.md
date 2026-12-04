# GTP_CLKBUFGMUX_E2

**适用目标**　pangomicro/titan2 / clock。

在两路持续振荡的时钟之间切换全局时钟源。若时钟会停振，需要另外设计并验证 DETECT_CLK 状态。

## 用途

把两路时钟中的一路切换到同一条全局网络，例如运行中切换工作参考源。本例要求切换期间两个输入时钟都保持运行。

## 完整示例

```verilog
module gtp_clkbufgmux_e2_example(
    input wire i_clk0,
    input wire i_clk1,
    input wire i_select,
    output wire o_clk
);

    GTP_CLKBUFGMUX_E2 #(
        .INIT_SEL("CLK0"),                  // 参数，上电初始选输入 0。
        .TRIGGER_MODE("NEGEDGE")            // 参数，在下降沿控制切换。
    )u_core(
        .CLKIN0(i_clk0),                    // 1 位，切换前的运行时钟。
        .CLKIN1(i_clk1),                    // 1 位，待切入的运行时钟。
        .DETECT_CLK0(1'b1),                 // 1 位，本例保证 CLKIN0 一直运行。
        .DETECT_CLK1(1'b1),                 // 1 位，本例保证 CLKIN1 一直运行。
        .SEL(i_select),                     // 1 位，低选 CLKIN0，高选 CLKIN1。
        .CLKOUT(o_clk)                      // 1 位，切换后的全局时钟。
    );
endmodule
```

## 输入与预期

初始选择 0，确认稳态输出频率等于 CLKIN0。再拉高 SEL，等待切换完成后确认输出周期等于 CLKIN1。图中只标选择关系，不固定切换等待时间。

![本例时序](gtp_clkbufgmux_e2-timing.svg) · [时序图源文件](gtp_clkbufgmux_e2-timing.json)

[Pango Titan2 原语指南 UG050007 入口](https://www.pangomicro.com/en/product/titan_family/194.html) · [Logos2 原语指南](https://www.pangomicro.com/en/uploads/67142089_1729131824.pdf)

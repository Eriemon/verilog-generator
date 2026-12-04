# GTP_CLKBUFGCE

**适用目标**　Pango Titan2 / clock。

全局时钟门控，CE 经器件内部同步。

## 用途

在专用全局时钟缓冲上启停整条时钟分支。适合需暂停一个时钟域并在恢复后继续提供完整时钟脉冲的场合。

## 完整例化

```verilog
module gtp_clkbufgce_example(
    output wire o_clk,
    input wire i_clk,
    input wire i_enable
);

    GTP_CLKBUFGCE #(
        .SIM_DEVICE("TITAN2"),            // 参数，采用本系列时钟使能同步行为。
        .DEFAULT_VALUE(1'b0)              // 参数，门控后停在低电平。
    )u_core(
        .CLKOUT(o_clk),                   // 1 位，送到相应时钟网络。
        .CLKIN(i_clk),                    // 1 位，来自可达时钟源。
        .CE(i_enable)                     // 1 位，在工具要求的时序窗口内切换。
    );
endmodule
```

## 输入与预期

保持源时钟运行，检查稳态周期和边沿数相同。再关闭 CE，等待内部同步级后输出停低，重新开启后恢复完整周期。

![本例时序](gtp_clkbufgce-timing.svg) · [时序图源文件](gtp_clkbufgce-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_CLKBUFGCE.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

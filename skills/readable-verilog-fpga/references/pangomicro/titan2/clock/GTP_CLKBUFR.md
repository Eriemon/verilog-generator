# GTP_CLKBUFR

**适用目标**　Pango Titan2 / clock。

将时钟送入区域网络，负载须在该网络的可达区域。

## 用途

通过区域时钟网络驱动同一区域内的时序负载。适合局部接口及其相邻逻辑共用一个时钟时，按该网络的物理覆盖范围安排布局。

## 完整例化

```verilog
module gtp_clkbufr_example(
    output wire o_clk,
    input wire i_clk
);

    GTP_CLKBUFR u_core(
        .CLKOUT(o_clk),                   // 1 位，送到相应时钟网络。
        .CLKIN(i_clk)                     // 1 位，来自可达时钟源。
    );
endmodule
```

## 输入与预期

保持源时钟运行，检查稳态周期和边沿数相同。

![本例时序](gtp_clkbufr-timing.svg) · [时序图源文件](gtp_clkbufr-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_CLKBUFR.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

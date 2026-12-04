# GTP_CLKBUFG

**适用目标**　Pango Titan2 / clock。

将时钟送入全局网络。

## 用途

将一个时钟源送上全局时钟网络，供多个区域的时序逻辑共同采样。适合高扇出时钟，需在布局报告中核对时钟源到全局缓冲的可达性。

## 完整例化

```verilog
module gtp_clkbufg_example(
    output wire o_clk,
    input wire i_clk
);

    GTP_CLKBUFG u_core(
        .CLKOUT(o_clk),                   // 1 位，送到相应时钟网络。
        .CLKIN(i_clk)                     // 1 位，来自可达时钟源。
    );
endmodule
```

## 输入与预期

保持源时钟运行，检查稳态周期和边沿数相同。

![本例时序](gtp_clkbufg-timing.svg) · [时序图源文件](gtp_clkbufg-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_CLKBUFG.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

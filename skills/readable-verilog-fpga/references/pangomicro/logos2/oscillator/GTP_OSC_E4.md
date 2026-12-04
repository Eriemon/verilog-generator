# GTP_OSC_E4

**适用目标**　pangomicro/logos2 / oscillator。

提供无需外部参考的片内时钟。确切频率和容差取决于具体器件及工作条件。

## 用途

使用芯片内部振荡器给片内逻辑供钟。适合板级参考钟尚未就绪时的启动控制，或能容忍器件振荡频率偏差的低精度计数。

## 完整示例

```verilog
module gtp_osc_e4_example(
    input wire i_disable,
    output wire o_clk
);

    GTP_OSC_E4 u_core(
        .EN_N(i_disable),                   // 1 位，低有效，启用片内振荡器。
        .CLKOUT(o_clk)                      // 1 位，经内部振荡路径输出的时钟。
    );
endmodule
```

## 输入与预期

先使能并等待起振，再连续观察多个周期。图仅画使能稳定后的时钟；停止和重启时不要假定首沿位置。

![本例时序](gtp_osc_e4-timing.svg) · [WaveDrom 源文件](gtp_osc_e4-timing.json)

[Pango Titan2 原语指南 UG050007 入口](https://www.pangomicro.com/en/product/titan_family/194.html) · [Logos2 原语指南](https://www.pangomicro.com/en/uploads/67142089_1729131824.pdf)

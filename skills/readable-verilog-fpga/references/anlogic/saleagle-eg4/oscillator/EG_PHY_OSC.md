# EG_PHY_OSC

**适用目标**　anlogic/saleagle-eg4 / oscillator。

用 EG4 的物理振荡器给片内逻辑供钟。定时约束和频率容差按所选具体器件配置。

## 用途

使用 Eagle 器件片内振荡器，为独立运行的控制逻辑提供本地时钟。适合无需外部频率基准、且时序预算能容纳振荡频率偏差的场合。

## 完整示例

```verilog
module eg_phy_osc_example(
    output wire o_clk
);

    EG_PHY_OSC #(
        .STDBY("DISABLE")                   // 参数，本例关闭待机功能。
    )u_core(
        .osc_dis(1'b0),                     // 1 位，保持振荡器工作。
        .osc_clk(o_clk)                     // 1 位，片内时钟输出。
    );
endmodule
```

## 输入与预期

保持 osc_dis 为低。稳态应持续输出时钟；开源声明可检查例化，频率和启动时间需使用 TD 模型或在板上测量。

![本例时序](eg_phy_osc-timing.svg) · [WaveDrom 源文件](eg_phy_osc-timing.json)

[Anlogic SALEAGLE EG4 系列](https://www.anlogic.com/en/product/fpga/saleagle/eg4) · [Yosys EG4 技术库声明](https://github.com/YosysHQ/yosys/blob/main/techlibs/anlogic/eagle_bb.v)

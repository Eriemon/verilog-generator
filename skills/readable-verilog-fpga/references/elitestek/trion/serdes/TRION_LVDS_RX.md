# TRION_LVDS_RX · Interface Designer 输入解串

**适用目标**　elitestek / Trion。在支持所选串化比的 Trion 器件和 LVDS 接收引脚上配置 RX。Interface Designer 的 IN 是送回 FPGA fabric 的并行数据，工程生成的顶层端口名取决于实例命名。

## 用途

把 Interface Designer 配置的 LVDS 接收通道接入业务逻辑。本页的 fabric 侧示例在字边界确认后锁存解串结果，供后续模块按字消费。

## 参数与连接

以配置为 8 位的接收通道为例，用户端在 SLOWCLK 域接收整字。

```verilog
module trion_lvds_rx_example(
    input wire word_clk,
    input wire word_aligned,
    input wire [7:0] lvds_rx_word,
    output reg [7:0] rx_byte
);

    // lvds_rx_word 是设计器生成的并行 IN 接口；字边界确认后才让业务取样。
    always @(posedge word_clk) begin
        if (word_aligned) rx_byte <= lvds_rx_word;
    end
endmodule
```

## 采样与边界

RXP、RXN 绑定实际差分对，FASTCLK 用于采样/解串，SLOWCLK 用于低速并行域。核对该系列与封装支持的串化比、时钟和训练机制；不要在 fabric 再串一次。

## 输入与预期

![本例时序](trion_lvds_rx-timing.svg)

[WaveDrom 源文件](trion_lvds_rx-timing.json)

输入在采样沿前稳定。输出按沿后值显示，使能低时保持上次结果。

先在测试发送端送 00、FF，再按固定帧界送 53、A6。训练完成后两字应交替恢复；将 P/N 对换可从互补结果定位极性问题。

[Trion T20 LVDS RX 接口及 pad 定义](https://www.efinixinc.com/docs/trion20-ds-v3.5.pdf#page=22)

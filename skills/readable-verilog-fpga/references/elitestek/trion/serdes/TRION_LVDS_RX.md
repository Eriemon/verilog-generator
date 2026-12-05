# TRION_LVDS_RX · Interface Designer 输入解串

**适用目标**　elitestek / Trion。在支持所选串化比的 Trion 器件和 LVDS 接收引脚上配置 RX。Interface Designer 的 IN 是送回 FPGA fabric 的并行数据，工程生成的顶层端口名取决于实例命名。

## 用途

把 Interface Designer 配置的 LVDS 接收通道接入业务逻辑。本页的 fabric 侧示例在字边界确认后锁存解串结果，供后续模块按字消费。

## 参数与连接

以配置为 8 位的接收通道为例，用户端在 SLOWCLK 域接收整字。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: TRION_LVDS_RX
// Module Name: trion_lvds_rx_example
// Description: Demonstrates serial/parallel conversion.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: TRION_LVDS_RX.md
// Dependencies: None
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: TRION_LVDS_RX
// 模块名称: trion_lvds_rx_example
// 模块说明: 把 Interface Designer 配置的 LVDS 接收通道接入业务逻辑。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: TRION_LVDS_RX.md
// 依赖文件: 无
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module trion_lvds_rx_example
(
	//----------------时钟与复位----------------//
	input wire i_word_clk,                      // 并行字时钟

	//-----------------串并转换-----------------//
	input wire i_word_aligned,                  // 接收字边界已对齐
	input wire [7:0] i_lvds_rx_word,            // 接收器解串后的并行字
	output reg [7:0] o_rx_byte                  // 在字边界采样的字节
);

	//-------------主要任务处理区域-------------//
	// i_lvds_rx_word 是设计器生成的并行 IN 接口；字边界确认后才让业务取样。
	always@(posedge i_word_clk)begin
		if(i_word_aligned)o_rx_byte <= i_lvds_rx_word;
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

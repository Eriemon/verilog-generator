# GTP_OSERDES_E2 · SDR4TO1 单向数据发送

**适用目标**　pangomicro / Logos2。与 GTP_ISERDES_E2 的 SDR1TO4 配成单沿链路。保留所选管脚配置对 SERCLK 与 OCLK 的专用时钟连接。

## 用途

在字时钟沿装入并行数据，再按高速时钟逐位送到输出管脚。适合源同步发送链路，让内部逻辑每次提供一个字，并由专用 I/O 电路完成位级发送。

## 参数与连接

例化选择 4:1、单向数据、无级联、无延迟校准。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_OSERDES_E2
// Module Name: gtp_oserdes_e2_example
// Description: Uses GTP_OSERDES_E2 for serial/parallel conversion.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_OSERDES_E2.md
// Dependencies: GTP_OSERDES_E2
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_OSERDES_E2
// 模块名称: gtp_oserdes_e2_example
// 模块说明: 在字时钟沿装入并行数据，再按高速时钟逐位送到输出管脚。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_OSERDES_E2.md
// 依赖文件: GTP_OSERDES_E2
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_oserdes_e2_example
(
	//-----------------串并转换-----------------//
	input wire [3:0] i_tx_word,                 // 待串行化的发送字

	//----------------时钟与复位----------------//
	input wire i_word_clk,                      // OCLKDIV：装载字的低速时钟
	input wire i_ser_clk,                       // SERCLK：串化级时钟，按 SDR4:1 使用四个高速位槽
	input wire i_out_clk,                       // OCLK：输出级高速时钟，保持模板相位
	input wire i_reset,                         // RST：高有效本地复位

	//-----------------串并转换-----------------//
	output wire o_serial_out                    // DO：发送数据接本系列输出缓冲
);

	//--------------模块实例化区域--------------//
	// 例化选择 4:1、单向数据、无级联、无延迟校准。
	GTP_OSERDES_E2 #(
		.OSERDES_MODE("SDR4TO1"),               // 参数，每个低速字含四个单沿发送位。
		.TSERDES_EN("FALSE"),                   // 参数，不对三态控制进行串化。
		.OCASCADE_EN("FALSE")                   // 参数，不连接级联扩宽单元。
	)u_core(
		.DI({4'b0, i_tx_word}),                 // 8 位，本模式四个并行数据位，物理口其余位固定零。
		.OCLKDIV(i_word_clk),                   // 1 位，装载字的低速时钟。
		.SERCLK(i_ser_clk),                     // 1 位，串化级时钟，按 SDR4:1 使用四个高速位槽。
		.OCLK(i_out_clk),                       // 1 位，输出级高速时钟，保持模板相位。
		.OCE(1'b1),                             // 1 位，允许数据通路连续工作。
		.TCE(1'b1),                             // 1 位，三态控制不门控。
		.RST(i_reset),                          // 1 位，高有效本地复位。
		.TI(8'b0),                              // 8 位，单向输出，不发动态三态序列。
		.MIPI_CTRL(1'b0),                       // 1 位，未使用 MIPI 模式。
		.UPD0_SHIFT(1'b0),                      // 1 位，关闭第一级动态移位。
		.UPD1_SHIFT(1'b0),                      // 1 位，关闭第二级动态移位。
		.OSHIFTIN0(1'b0),                       // 1 位，未级联，移位输入 0 固定低。
		.OSHIFTIN1(1'b0),                       // 1 位，未级联，移位输入 1 固定低。
		.TBYTE_IN(1'b0),                        // 1 位，不使用字节三态控制。
		.DO(o_serial_out),                      // 1 位，发送数据接本系列输出缓冲。
		.TQ(),                                  // 1 位，未使用三态输出。
		.TFB(),                                 // 1 位，不使用三态反馈。
		.TERM_FB(),                             // 1 位，不使用终端反馈。
		.OSHIFTOUT0(),                          // 1 位，无级联下一级。
		.OSHIFTOUT1()                           // 1 位，第二级联输出也留空。
	);
endmodule
```

## 采样与边界

SDR 不能套用 OSER4 DDR 方案的 2:1 钟比。调试时先确认每字的高速沿数，再检查首位和跨字切换。

## 输入与预期

![本例时序](gtp_oserdes_e2-timing.svg)

[WaveDrom 源文件](gtp_oserdes_e2-timing.json)

字界已对齐。先传全零字，再传全一字，每格是一个串行位槽；字装载至线路的流水延迟未画入。

先发送全 0、全 1 验证有效输出位，再交替传 4’hD 和 4’h2。按约定的 LSB-first，串行位槽分别为 1,0,1,1 和 0,1,0,0。复位释放后以训练字确定字边界及流水延迟，再逐字对照两组不同的字。

[Logos2 GTP · ILOGIC/OLOGIC](https://www.pangomicro.com/en/uploads/67142089_1729131824.pdf#page=193)；器件归属按 PDS 2022.2-SP6.10 的对应系列 common/lib/gtp_lib.v 核对。

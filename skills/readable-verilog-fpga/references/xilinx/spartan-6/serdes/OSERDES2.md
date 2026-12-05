# OSERDES2 · 4:1 SDR 输出

**适用目标**　xilinx / Spartan-6。四路并行位随专用 IOCE 选通进入高速发送通路。这里是单向、非训练、无扩宽的实例。

## 用途

在字时钟沿装入并行数据，再按高速时钟逐位送到输出管脚。适合源同步发送链路，让内部逻辑每次提供一个字，并由专用 I/O 电路完成位级发送。

## 参数与连接

数据在对应并行采样沿前稳定。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: OSERDES2
// Module Name: oserdes2_example
// Description: Uses OSERDES2 for serial/parallel conversion.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: OSERDES2.md
// Dependencies: OSERDES2
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: OSERDES2
// 模块名称: oserdes2_example
// 模块说明: 在字时钟沿装入并行数据，再按高速时钟逐位送到输出管脚。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: OSERDES2.md
// 依赖文件: OSERDES2
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module oserdes2_example
(
	//----------------时钟与复位----------------//
	input wire i_io_clk,                        // CLK0：高速 I/O 时钟，SDR 每个有效沿传一位
	input wire i_word_clk,                      // CLKDIV：四分频并行字钟

	//-----------------串并转换-----------------//
	input wire i_serdes_strobe,                 // IOCE：连接专用时钟网络的 SERDESSTROBE，给出成字节拍

	//----------------时钟与复位----------------//
	input wire i_reset,                         // RST：高有效复位，两个时钟稳定后释放

	//-----------------串并转换-----------------//
	input wire [3:0] i_tx_word,                 // 待串行化的发送字
	output wire o_serial_out                    // OQ：发送结果连接输出缓冲
);

	//--------------模块实例化区域--------------//
	// 数据在对应并行采样沿前稳定。
	OSERDES2 #(
		.DATA_WIDTH(4),                         // 参数，每个字发送 4 位。
		.DATA_RATE_OQ("SDR"),                   // 参数，使用单沿串化。
		.DATA_RATE_OT("SDR"),                   // 参数，三态路径配置相同模式。
		.SERDES_MODE("NONE")                    // 参数，单独一个单元完成本例宽度。
	)u_core(
		.CLK0(i_io_clk),                        // 1 位，高速 I/O 时钟，SDR 每个有效沿传一位。
		.CLK1(1'b0),                            // 1 位，本 SDR 配置只用 CLK0。
		.CLKDIV(i_word_clk),                    // 1 位，四分频并行字钟。
		.IOCE(i_serdes_strobe),                 // 1 位，连接专用时钟网络的 SERDESSTROBE，给出成字节拍。
		.RST(i_reset),                          // 1 位，高有效复位，两个时钟稳定后释放。
		.OCE(1'b1),                             // 1 位，连续发送数据字。
		.D1(i_tx_word[0]),                      // 1 位，并行第 0 位绑定 D1。
		.D2(i_tx_word[1]),                      // 1 位，并行第 1 位绑定 D2。
		.D3(i_tx_word[2]),                      // 1 位，并行第 2 位绑定 D3。
		.D4(i_tx_word[3]),                      // 1 位，并行第 3 位绑定 D4。
		.T1(1'b0),                              // 1 位，单向输出持续驱动，不发三态序列。
		.T2(1'b0),                              // 1 位，单向输出持续驱动，不发三态序列。
		.T3(1'b0),                              // 1 位，单向输出持续驱动，不发三态序列。
		.T4(1'b0),                              // 1 位，单向输出持续驱动，不发三态序列。
		.TCE(1'b1),                             // 1 位，三态通路使能固定有效。
		.TRAIN(1'b0),                           // 1 位，发送业务数据，未选择训练模式。
		.SHIFTIN1(1'b0),                        // 1 位，本例无外部宽度级联。
		.SHIFTIN2(1'b0),                        // 1 位，本例无外部宽度级联。
		.SHIFTIN3(1'b0),                        // 1 位，本例无外部宽度级联。
		.SHIFTIN4(1'b0),                        // 1 位，本例无外部宽度级联。
		.OQ(o_serial_out),                      // 1 位，发送结果连接输出缓冲。
		.TQ()                                   // 1 位，单向口不用输出三态控制。
	);
endmodule
```

## 采样与边界

比较输入字与线上数据前先确定从 IOCE 到首个有效位的流水关系。

## 输入与预期

![本例时序](oserdes2-timing.svg)

[WaveDrom 源文件](oserdes2-timing.json)

字界已对齐。先传全零字，再传全一字，每格是一个串行位槽；字装载至线路的流水延迟未画入。

用逐位移动的 1 标记字界和位序，随后发送 D、2；若两个字拼接错误，优先核对 IOCE 相位和一字四个采样沿。

[ISE UG615 · Spartan-6 SERDES](https://docs.amd.com/api/khub/documents/vQtlI_b91BnfgS4vomaVZg/content#page=136)

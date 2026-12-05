# GTP_OSERDES_FIFO

**适用目标**　Pango Titan2 / serdes。

串并转换旁的专用 I/O FIFO。示例采用同频、相位可不同的连续字时钟，提供启动缓冲。EN 是通路控制；接口没有独立的用户读请求和写请求。

## 用途

在并行发送逻辑与输出串化器之间缓冲数据字，并让每个位槽的三态控制与数据同步到达。适合带输出使能或换向要求的源同步发送接口。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_OSERDES_FIFO
// Module Name: gtp_oserdes_fifo_example
// Description: Uses GTP_OSERDES_FIFO for serial/parallel conversion.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_OSERDES_FIFO.md
// Dependencies: GTP_OSERDES_FIFO
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_OSERDES_FIFO
// 模块名称: gtp_oserdes_fifo_example
// 模块说明: 在并行发送逻辑与输出串化器之间缓冲数据字，并让每个位槽的三态控制与数据同步到达。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_OSERDES_FIFO.md
// 依赖文件: GTP_OSERDES_FIFO
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_oserdes_fifo_example
(
	//-----------------串并转换-----------------//
	output wire [7:0] o_byte,                   // DOUT：读出的并行字
	output wire [7:0] o_tristate,               // TOUT：对应输出字的八位三态控制
	input wire [7:0] i_byte,                    // DIN：送入 I/O FIFO 的并行字
	input wire [7:0] i_tristate,                // TIN：随输入字传递的八个位槽的三态控制

	//----------------时钟与复位----------------//
	input wire i_reset,                         // RST：高有效复位，释放时两侧时钟必须运行

	//-----------------串并转换-----------------//
	input wire i_enable,                        // EN：启用数据通路，内部产生读写时序

	//------------------写端口------------------//
	input wire i_write_clk,                     // WCLK：输入字的时钟

	//------------------读端口------------------//
	input wire i_read_clk,                      // RCLK：输出字的时钟

	//-----------------串并转换-----------------//
	output wire o_empty,                        // EMPTY：空状态；读取时考虑内部标志延迟
	output wire o_full                          // FULL：满状态；监测两侧时钟失配
);

	//--------------模块实例化区域--------------//
	// GTP_OSERDES_FIFO：在并行发送逻辑与输出串化器之间缓冲数据字，并让每个位槽的三态控制与数据同步到达。
	GTP_OSERDES_FIFO #(
		.FIFO_BYPASS("FALSE"),                  // 参数，显式启用内部 FIFO。
		.WCLK_INV("FALSE"),                     // 参数，写时钟保持原极性。
		.RCLK_INV("FALSE")                      // 参数，读时钟保持原极性。
	)u_core(
		.DOUT(o_byte),                          // 8 位，读出的并行字。
		.TOUT(o_tristate),                      // 8 位，对应输出字的八位三态控制。
		.DIN(i_byte),                           // 8 位，送入 I/O FIFO 的并行字。
		.TIN(i_tristate),                       // 8 位，随输入字传递的八个位槽的三态控制。
		.RST(i_reset),                          // 1 位，高有效复位，释放时两侧时钟必须运行。
		.EN(i_enable),                          // 1 位，启用数据通路，内部产生读写时序。
		.WCLK(i_write_clk),                     // 1 位，输入字的时钟。
		.RCLK(i_read_clk),                      // 1 位，输出字的时钟。
		.EMPTY(o_empty),                        // 1 位，空状态；读取时考虑内部标志延迟。
		.FULL(o_full)                           // 1 位，满状态；监测两侧时钟失配。
	);
endmodule
```

## 输入与预期

稳定使能并连续输入带不同三态掩码的字。在稳态输出流中按顺序寻找 A5/00、3C/FF 两对。波形省略启动等待，TOUT 和 DOUT 必须成对出现。

![本例时序](gtp_oserdes_fifo-timing.svg) · [时序图源文件](gtp_oserdes_fifo-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_OSERDES_FIFO.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

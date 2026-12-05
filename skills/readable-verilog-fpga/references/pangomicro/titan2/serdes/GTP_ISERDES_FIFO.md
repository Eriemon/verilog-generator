# GTP_ISERDES_FIFO

**适用目标**　Pango Titan2 / serdes。

串并转换旁的专用 I/O FIFO。示例采用同频、相位可不同的连续字时钟，提供启动缓冲。EN 是通路控制；接口没有独立的用户读请求和写请求。

## 用途

在输入解串器与接收字时钟域之间缓冲并行数据，并将有效位与数据一同传递。适合两个字时钟持续运行、需要吸收相位差的接收通路。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_ISERDES_FIFO
// Module Name: gtp_iserdes_fifo_example
// Description: Uses GTP_ISERDES_FIFO for serial/parallel conversion.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_ISERDES_FIFO.md
// Dependencies: GTP_ISERDES_FIFO
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_ISERDES_FIFO
// 模块名称: gtp_iserdes_fifo_example
// 模块说明: 在输入解串器与接收字时钟域之间缓冲并行数据，并将有效位与数据一同传递。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_ISERDES_FIFO.md
// 依赖文件: GTP_ISERDES_FIFO
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_iserdes_fifo_example
(
	//-----------------串并转换-----------------//
	output wire [7:0] o_byte,                   // DOUT：读出的并行字
	output wire o_valid,                        // VALID_O：与当前输出字同拍的有效位
	input wire [7:0] i_byte,                    // DIN：送入 I/O FIFO 的并行字
	input wire i_valid,                         // VALID_I：与当前输入字一同存储的有效位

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
	// GTP_ISERDES_FIFO：在输入解串器与接收字时钟域之间缓冲并行数据，并将有效位与数据一同传递。
	GTP_ISERDES_FIFO #(
		.FIFO_BYPASS("FALSE"),                  // 参数，显式启用内部 FIFO。
		.WCLK_INV("FALSE"),                     // 参数，写时钟保持原极性。
		.RCLK_INV("FALSE")                      // 参数，读时钟保持原极性。
	)u_core(
		.DOUT(o_byte),                          // 8 位，读出的并行字。
		.VALID_O(o_valid),                      // 1 位，与当前输出字同拍的有效位。
		.DIN(i_byte),                           // 8 位，送入 I/O FIFO 的并行字。
		.VALID_I(i_valid),                      // 1 位，与当前输入字一同存储的有效位。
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

使能后等待内部流水启动，输入带有效标记的 A5、3C。以 VALID_O 为准，检查读出的两字顺序。波形按收发事件排列，省略中间等待。

![本例时序](gtp_iserdes_fifo-timing.svg) · [时序图源文件](gtp_iserdes_fifo-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_ISERDES_FIFO.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

# ISERDESE3 · 8 位 DDR 输入解串

**适用目标**　xilinx / Zynq UltraScale+ MPSoC。用于支持此 SelectIO 单元的 bank。例用 8 位 DDR，关闭内置 FIFO。没有 E2 的 BITSLIP 引脚；需要动态字对齐时在 fabric 维护相邻两个字并选择位窗。

## 用途

在 I/O 侧用高速采样时钟接收一条串行数据线，再在字时钟域输出多个并行位。适合有转发时钟的接收接口；使用并行字前要确认采样相位、位序和字边界。

## 参数与连接

高速与字时钟比为 4:1。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: ISERDESE3
// Module Name: iserdese3_example
// Description: Uses ISERDESE3 for serial/parallel conversion.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: ISERDESE3.md
// Dependencies: ISERDESE3
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: ISERDESE3
// 模块名称: iserdese3_example
// 模块说明: 在 I/O 侧用高速采样时钟接收一条串行数据线，再在字时钟域输出多个并行位。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: ISERDESE3.md
// 依赖文件: ISERDESE3
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module iserdese3_example
(
	//-----------------串并转换-----------------//
	input wire i_serial_in,                     // D：单比特输入，按约束放置输入缓冲和可选延迟

	//----------------时钟与复位----------------//
	input wire i_bit_clk,                       // CLK：高速采样时钟
	input wire i_word_clk,                      // CLKDIV：字时钟，高速钟的四分频
	input wire i_reset,                         // RST：高有效复位

	//-----------------串并转换-----------------//
	output wire [7:0] o_rx_raw                  // Q：8 位字，按训练结果建立物理 Q 位到协议位的映射
);

	//--------------模块实例化区域--------------//
	// 高速与字时钟比为 4:1。
	ISERDESE3 #(
		.DATA_WIDTH(8),                         // 参数，8 个高速半周期形成 1 个字。
		.FIFO_ENABLE("FALSE"),                  // 参数，不跨内置读 FIFO，使用 CLKDIV 并行输出。
		.IS_CLK_B_INVERTED(1'b1),               // 参数，由单元输入反相得到互补采样钟，CLK_B 可接同一时钟。
		.SIM_DEVICE("ULTRASCALE_PLUS")          // 参数，与当前子系列一致的 UNISIM 仿真模式。
	)u_core(
		.D(i_serial_in),                        // 1 位，单比特输入，按约束放置输入缓冲和可选延迟。
		.CLK(i_bit_clk),                        // 1 位，高速采样时钟。
		.CLK_B(i_bit_clk),                      // 1 位，与上述 IS_CLK_B_INVERTED 配合取得互补时钟。
		.CLKDIV(i_word_clk),                    // 1 位，字时钟，高速钟的四分频。
		.RST(i_reset),                          // 1 位，高有效复位。
		.FIFO_RD_CLK(1'b0),                     // 1 位，关闭内置 FIFO，不使用读钟。
		.FIFO_RD_EN(1'b0),                      // 1 位，关闭内置 FIFO，不发读使能。
		.Q(o_rx_raw),                           // 8 位，8 位字，按训练结果建立物理 Q 位到协议位的映射。
		.FIFO_EMPTY(),                          // 1 位，FIFO 禁用，空标志留空。
		.INTERNAL_DIVCLK()                      // 1 位，本例从专用时钟网络取得字钟，未用此输出。
	);
endmodule
```

## 采样与边界

在 CLKDIV 域检查完整字。用逐位移动的 1 确认每个 Q 位接收的位槽，避免把相位偏移误判为位反转。

## 输入与预期

![本例时序](iserdese3-timing.svg)

[WaveDrom 源文件](iserdese3-timing.json)

字界已对齐。先传全零字，再传全一字，每格是一个串行位槽；字装载至线路的流水延迟未画入。

连续发 8 个零、8 个一，再循环发 8’h53 和 8’hA6；对齐后应逐字恢复 00、FF 和交替测试字。复位、换相或失去训练后重新屏蔽 valid。

[UG974 ISERDESE3](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries/ISERDESE3) · [UG861 互补时钟约束](https://docs.amd.com/r/en-US/ug861-ultrascale-selectio/ISERDESE3-Ports)

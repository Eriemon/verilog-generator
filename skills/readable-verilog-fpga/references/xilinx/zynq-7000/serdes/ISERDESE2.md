# ISERDESE2 · 与 OSERDESE2 配套的 1:4 接收

**适用目标**　xilinx / Zynq-7000。示例为 NETWORKING、DDR、DATA_WIDTH=4。UG471 规定最早收到的位出现在所用 Q 输出中编号最高者，因此把最早位接回用户字 bit0 时应取 Q4。

## 用途

在 I/O 侧用高速采样时钟接收一条串行数据线，再在字时钟域输出多个并行位。适合有转发时钟的接收接口；使用并行字前要确认采样相位、位序和字边界。

## 参数与连接

高速 CLK 和 CLKDIV 为 2:1，CLK 与 CLKB 使用互补的采样边沿。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: ISERDESE2
// Module Name: iserdese2_example
// Description: Uses ISERDESE2 for serial/parallel conversion.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: ISERDESE2.md
// Dependencies: ISERDESE2
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: ISERDESE2
// 模块名称: iserdese2_example
// 模块说明: 在 I/O 侧用高速采样时钟接收一条串行数据线，再在字时钟域输出多个并行位。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: ISERDESE2.md
// 依赖文件: ISERDESE2
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module iserdese2_example
(
	//-----------------串并转换-----------------//
	input wire i_serial_in,                     // D：来自输入缓冲的位流

	//----------------时钟与复位----------------//
	input wire i_bit_clk,                       // CLK：高速正向采样时钟
	input wire i_bit_clk_b,                     // CLKB：与 CLK 互补的高速时钟，按专用时钟网络实现
	input wire i_word_clk,                      // CLKDIV：并行输出字时钟

	//-----------------串并转换-----------------//
	input wire i_slip,                          // BITSLIP：在 CLKDIV 域按手册给校准请求，锁定后保持低

	//----------------时钟与复位----------------//
	input wire i_reset,                         // RST：高有效复位，留出字时钟恢复期

	//-----------------串并转换-----------------//
	output wire [3:0] o_rx_word                 // 接收并行数据字
);

	//--------------模块实例化区域--------------//
	// 高速 CLK 和 CLKDIV 为 2:1，CLK 与 CLKB 使用互补的采样边沿。
	ISERDESE2 #(
		.DATA_RATE("DDR"),                      // 参数，两个高速边沿均用于采样。
		.DATA_WIDTH(4),                         // 参数，每字解串为四位。
		.INTERFACE_TYPE("NETWORKING"),          // 参数，通用源同步接收；允许网络模式 BITSLIP。
		.IOBDELAY("NONE"),                      // 参数，数据走 D 直入，旁路 DDLY。
		.NUM_CE(1),                             // 参数，使用 CE1 控制采样。
		.SERDES_MODE("MASTER")                  // 参数，单 MASTER 即可容纳四位。
	)u_core(
		.D(i_serial_in),                        // 1 位，来自输入缓冲的位流。
		.DDLY(1'b0),                            // 1 位，未选 IDELAY 数据通路。
		.CLK(i_bit_clk),                        // 1 位，高速正向采样时钟。
		.CLKB(i_bit_clk_b),                     // 1 位，与 CLK 互补的高速时钟，按专用时钟网络实现。
		.CLKDIV(i_word_clk),                    // 1 位，并行输出字时钟。
		.CLKDIVP(1'b0),                         // 1 位，本网络模式不用 PHASER 分频输入。
		.CE1(1'b1),                             // 1 位，采样始终使能。
		.CE2(1'b1),                             // 1 位，单 CE 配置，备用使能固定高。
		.BITSLIP(i_slip),                       // 1 位，在 CLKDIV 域按手册给校准请求，锁定后保持低。
		.RST(i_reset),                          // 1 位，高有效复位，留出字时钟恢复期。
		.OCLK(1'b0),                            // 1 位，此模式不用输出时钟路径。
		.OCLKB(1'b0),                           // 1 位，此模式不用反相输出时钟。
		.OFB(1'b0),                             // 1 位，未启用输出反馈通路。
		.DYNCLKSEL(1'b0),                       // 1 位，不动态切换高速时钟极性。
		.DYNCLKDIVSEL(1'b0),                    // 1 位，不动态切换分频时钟极性。
		.SHIFTIN1(1'b0),                        // 1 位，不级联，第一移位输入固定低。
		.SHIFTIN2(1'b0),                        // 1 位，不级联，第二移位输入固定低。
		.Q4(o_rx_word[0]),                      // 1 位，按 LSB-first 约定，接收序列第 1 位。
		.Q3(o_rx_word[1]),                      // 1 位，按 LSB-first 约定，接收序列第 2 位。
		.Q2(o_rx_word[2]),                      // 1 位，按 LSB-first 约定，接收序列第 3 位。
		.Q1(o_rx_word[3])                       // 1 位，按 LSB-first 约定，接收序列第 4 位。
	);
endmodule
```

## 采样与边界

位滑按 CLKDIV 要求脉冲并等待结果稳定，DDR 的字移位规律与 SDR 不同。使用非周期对称的训练字，不把复位后的第一个字当成有效载荷。

## 输入与预期

![本例时序](iserdese2-timing.svg)

[WaveDrom 源文件](iserdese2-timing.json)

字界已对齐。先传全零字，再传全一字，每格是一个串行位槽；字装载至线路的流水延迟未画入。

先发送全 0、全 1 验证有效输出位，再交替传 4’hD 和 4’h2。按约定的 LSB-first，串行位槽分别为 1,0,1,1 和 0,1,0,0。复位释放后以训练字确定字边界及流水延迟，再逐字对照两组不同的字。

[UG471 · ISERDESE2 接收位序](https://docs.amd.com/api/khub/documents/IbGcnPFe6eF19RHma_Y~IA/content#page=146) · [UG953 · ISERDESE2](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/ISERDESE2)

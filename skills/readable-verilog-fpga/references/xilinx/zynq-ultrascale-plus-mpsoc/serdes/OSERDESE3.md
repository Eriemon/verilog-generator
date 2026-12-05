# OSERDESE3 · 8:1 DDR 单向输出

**适用目标**　xilinx / Zynq UltraScale+ MPSoC。同一并行字八位从 D[7:0] 进入，一路高速 OQ 输出。例使用同源高速和四分频时钟。

## 用途

在字时钟沿装入并行数据，再按高速时钟逐位送到输出管脚。适合源同步发送链路，让内部逻辑每次提供一个字，并由专用 I/O 电路完成位级发送。

## 参数与连接

关闭动态三态，使用数据输出通路。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: OSERDESE3
// Module Name: oserdese3_example
// Description: Uses OSERDESE3 for serial/parallel conversion.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: OSERDESE3.md
// Dependencies: OSERDESE3
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: OSERDESE3
// 模块名称: oserdese3_example
// 模块说明: 在字时钟沿装入并行数据，再按高速时钟逐位送到输出管脚。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: OSERDESE3.md
// 依赖文件: OSERDESE3
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module oserdese3_example
(
	//----------------时钟与复位----------------//
	input wire i_bit_clk,                       // CLK：高速 DDR 发送钟
	input wire i_word_clk,                      // CLKDIV：并行字时钟

	//-----------------串并转换-----------------//
	input wire [7:0] i_tx_byte,                 // D：8 位发送字，按外部协议安排位槽

	//----------------时钟与复位----------------//
	input wire i_reset,                         // RST：高有效复位，稳定时钟后释放

	//-----------------串并转换-----------------//
	output wire o_serial_out                    // OQ：串行输出接 I/O 缓冲
);

	//--------------模块实例化区域--------------//
	// 关闭动态三态，使用数据输出通路。
	OSERDESE3 #(
		.DATA_WIDTH(8),                         // 参数，每个字钟发送八个串行位。
		.SIM_DEVICE("ULTRASCALE_PLUS")          // 参数，选择与目标架构一致的功能模型。
	)u_core(
		.CLK(i_bit_clk),                        // 1 位，高速 DDR 发送钟。
		.CLKDIV(i_word_clk),                    // 1 位，并行字时钟。
		.D(i_tx_byte),                          // 8 位，8 位发送字，按外部协议安排位槽。
		.RST(i_reset),                          // 1 位，高有效复位，稳定时钟后释放。
		.T(1'b0),                               // 1 位，本例单向发送，三态输入固定不释放。
		.OQ(o_serial_out),                      // 1 位，串行输出接 I/O 缓冲。
		.T_OUT()                                // 1 位，单向缓冲不使用输出三态控制。
	);
endmodule
```

## 采样与边界

CLKDIV 每个有效采样点备好完整字；采用正常串化模式时 D[0] 先行。不要使用普通门控逻辑拼出高速钟。

## 输入与预期

![本例时序](oserdese3-timing.svg)

[WaveDrom 源文件](oserdese3-timing.json)

字界已对齐。先传全零字，再传全一字，每格是一个串行位槽；字装载至线路的流水延迟未画入。

发送 8’h53 后紧跟 8’hA6，第一字应为 1、1、0、0、1、0、1、0。结合接收侧训练确定出字延迟，再连续检查两字边界。

[UG974 OSERDESE3](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries/OSERDESE3)

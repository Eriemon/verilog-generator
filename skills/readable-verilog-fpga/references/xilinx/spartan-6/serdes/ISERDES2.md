# ISERDES2 · 带 IOCE 字选通的 1:4 SDR 接收

**适用目标**　xilinx / Spartan-6。使用 Spartan-6 单单元 NETWORKING 配置。IOCE 的相位由 I/O 时钟缓冲生成；不能直接套用后继器件的 CLKDIV-only 接线。

## 用途

在 I/O 侧用高速采样时钟接收一条串行数据线，再在字时钟域输出多个并行位。适合有转发时钟的接收接口；使用并行字前要确认采样相位、位序和字边界。

## 参数与连接

取单沿 1:4，采样和封装字用同一组派生时钟。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: ISERDES2
// Module Name: iserdes2_example
// Description: Uses ISERDES2 for serial/parallel conversion.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: ISERDES2.md
// Dependencies: ISERDES2
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: ISERDES2
// 模块名称: iserdes2_example
// 模块说明: 在 I/O 侧用高速采样时钟接收一条串行数据线，再在字时钟域输出多个并行位。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: ISERDES2.md
// 依赖文件: ISERDES2
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module iserdes2_example
(
	//----------------时钟与复位----------------//
	input wire i_io_clk,                        // CLK0：高速 I/O 时钟，SDR 每个有效沿传一位
	input wire i_word_clk,                      // CLKDIV：四分频并行字钟

	//-----------------串并转换-----------------//
	input wire i_serdes_strobe,                 // IOCE：连接专用时钟网络的 SERDESSTROBE，给出成字节拍

	//----------------时钟与复位----------------//
	input wire i_reset,                         // RST：高有效复位，两个时钟稳定后释放

	//-----------------串并转换-----------------//
	input wire i_serial_in,                     // D：从输入缓冲进入解串器
	output wire [3:0] o_rx_raw                  // 接收通路输出的原始数据
);

	//--------------模块实例化区域--------------//
	// 取单沿 1:4，采样和封装字用同一组派生时钟。
	ISERDES2 #(
		.DATA_WIDTH(4),                         // 参数，四位合并为一个并行字。
		.DATA_RATE("SDR"),                      // 参数，单边沿采样。
		.SERDES_MODE("NONE"),                   // 参数，四位独立工作，不跨单元级联。
		.INTERFACE_TYPE("NETWORKING")           // 参数，选择通用源同步接收路径。
	)u_core(
		.CLK0(i_io_clk),                        // 1 位，高速 I/O 时钟，SDR 每个有效沿传一位。
		.CLK1(1'b0),                            // 1 位，本 SDR 配置只用 CLK0。
		.CLKDIV(i_word_clk),                    // 1 位，四分频并行字钟。
		.IOCE(i_serdes_strobe),                 // 1 位，连接专用时钟网络的 SERDESSTROBE，给出成字节拍。
		.RST(i_reset),                          // 1 位，高有效复位，两个时钟稳定后释放。
		.D(i_serial_in),                        // 1 位，从输入缓冲进入解串器。
		.CE0(1'b1),                             // 1 位，允许连续采样。
		.BITSLIP(1'b0),                         // 1 位，沿用默认关闭位滑，静态字界需训练确认。
		.SHIFTIN(1'b0),                         // 1 位，未接扩宽级联。
		.Q1(o_rx_raw[0]),                       // 1 位，并行物理引脚 Q1；经训练确认位序。
		.Q2(o_rx_raw[1]),                       // 1 位，并行物理引脚 Q2；经训练确认位序。
		.Q3(o_rx_raw[2]),                       // 1 位，并行物理引脚 Q3；经训练确认位序。
		.Q4(o_rx_raw[3])                        // 1 位，并行物理引脚 Q4；经训练确认位序。
	);
endmodule
```

## 采样与边界

CLK0/SERDESSTROBE/字钟的相对位置影响字界；不同 FPGA 代的 bitslip 和时钟接口各自配置。

## 输入与预期

![本例时序](iserdes2-timing.svg)

[WaveDrom 源文件](iserdes2-timing.json)

字界已对齐。先传全零字，再传全一字，每格是一个串行位槽；字装载至线路的流水延迟未画入。

先将连续四位都驱动 0 或 1 检查有效位，再用 0001、0010、0100、1000 循环确定线路位槽。最后验证非对称字流跨字连续接收。

[ISE UG615 · Spartan-6 SERDES](https://docs.amd.com/api/khub/documents/vQtlI_b91BnfgS4vomaVZg/content#page=136)

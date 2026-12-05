# XPM_CDC_ASYNC_RST · 异步断言、目的域同步释放

**适用目标**　xilinx / Zynq UltraScale+ MPSoC。独立的目的时钟域各用一只复位同步宏。例子将板级低有效复位送入目的域，并将给业务的复位也定义为低有效。

## 用途

让外部复位立即作用于目的域，并在该域时钟沿上有序释放。适合一个板级复位驱动多个时钟域时，为每个域分别产生本地复位。

## 参数与连接

选低有效和三同步级。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: XPM_CDC_ASYNC_RST
// Module Name: xpm_cdc_async_rst_example
// Description: Uses xpm_cdc_async_rst for clock-domain crossing.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: XPM_CDC_ASYNC_RST.md
// Dependencies: xpm_cdc_async_rst
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: XPM_CDC_ASYNC_RST
// 模块名称: xpm_cdc_async_rst_example
// 模块说明: 让外部复位立即作用于目的域，并在该域时钟沿上有序释放。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: XPM_CDC_ASYNC_RST.md
// 依赖文件: xpm_cdc_async_rst
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module xpm_cdc_async_rst_example
(
	//----------------时钟与复位----------------//
	input wire i_board_rst_n,                   // src_arst：低电平异步断言

	//----------------目的时钟域----------------//
	input wire i_dst_clk,                       // dest_clk：解除复位所需的时钟
	output wire o_dst_rst_n                     // dest_arst：目的逻辑使用的低有效复位
);

	//--------------模块实例化区域--------------//
	// 选低有效和三同步级。
	xpm_cdc_async_rst #(
		.DEST_SYNC_FF(3),                       // 参数，目的域三级释放链。
		.RST_ACTIVE_HIGH(0)                     // 参数，src_arst、dest_arst 都是低有效。
	)u_core(
		.src_arst(i_board_rst_n),               // 1 位，低电平异步断言。
		.dest_clk(i_dst_clk),                   // 1 位，解除复位所需的时钟。
		.dest_arst(o_dst_rst_n)                 // 1 位，目的逻辑使用的低有效复位。
	);
endmodule
```

## 采样与边界

即使目的钟停走，也须能断言复位。输入解除后，目的时钟恢复并给足同步级数才释放。每个异步时钟域独立同步。

## 输入与预期

![本例时序](xpm_cdc_async_rst-timing.svg)

[WaveDrom 源文件](xpm_cdc_async_rst-timing.json)

低有效复位异步拉低；源复位在第一目的沿前释放，三级同步后输出释放。

停目的钟、拉低 src_arst，输出应进入低电平；恢复 src_arst 但保持停钟，输出仍低。以满足恢复时间的相位启动时钟，三级有效沿后检查输出高。

[AMD 7 系列 XPM 库](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/Xilinx-Parameterized-Macros) · [AMD Versal AI Core XPM 库](https://docs.amd.com/r/en-US/ug1353-versal-architecture-ai-libraries/Xilinx-Parameterized-Macros) · [宏参数与端口](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries/XPM_CDC_ASYNC_RST)

# GTP_OSERDES · OSER4 并串发送

**适用目标**　pangomicro / Logos。第一代 Logos，8 位 DI 的低四位决定 4:1 并行载荷。本例单向驱动，串行输出经选定的输出缓冲送到管脚。

## 用途

在字时钟沿装入并行数据，再按高速时钟逐位送到输出管脚。适合源同步发送链路，让内部逻辑每次提供一个字，并由专用 I/O 电路完成位级发送。

## 参数与连接

SERCLK 与 RCLK 的频率比为 2:1。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_OSERDES
// Module Name: gtp_oserdes_example
// Description: Uses GTP_OSERDES for serial/parallel conversion.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_OSERDES.md
// Dependencies: GTP_OSERDES
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_OSERDES
// 模块名称: gtp_oserdes_example
// 模块说明: 在字时钟沿装入并行数据，再按高速时钟逐位送到输出管脚。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_OSERDES.md
// 依赖文件: GTP_OSERDES
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_oserdes_example
(
	//-----------------串并转换-----------------//
	input wire [3:0] i_tx_word,                 // 待串行化的发送字

	//----------------时钟与复位----------------//
	input wire i_fast_clk,                      // SERCLK：普通 4:1 模式用高速串化时钟
	input wire i_word_clk,                      // RCLK：低速字时钟装入 tx_word
	input wire i_reset,                         // RST：高有效本地复位

	//-----------------串并转换-----------------//
	output wire o_serial_out                    // DO：串行数据送输出缓冲
);

	//--------------模块实例化区域--------------//
	// SERCLK 与 RCLK 的频率比为 2:1。
	GTP_OSERDES #(
		.OSERDES_MODE("OSER4")                  // 参数，普通 4:1 DDR 发送，无存储接口训练。
	)u_core(
		.DI({4'b0, i_tx_word}),                 // 8 位，输入低四位为并行字，高四位固定为零。
		.TI(4'b0000),                           // 4 位，单向数据引脚无需动态三态控制。
		.RCLK(i_word_clk),                      // 1 位，低速字时钟装入 tx_word。
		.SERCLK(i_fast_clk),                    // 1 位，普通 4:1 模式用高速串化时钟。
		.OCLK(i_fast_clk),                      // 1 位，本例连接同源高速钟；存储模式的专用相位应另配。
		.RST(i_reset),                          // 1 位，高有效本地复位。
		.DO(o_serial_out),                      // 1 位，串行数据送输出缓冲。
		.TQ()                                   // 1 位，本例不消费串行三态控制，输出留空。
	);
endmodule
```

## 采样与边界

与 GTP_ISERDES 配对时，按位槽确定接收端 DO[7:4] 的总线接线，再确定训练完成后何时放行 valid。

## 输入与预期

![本例时序](gtp_oserdes-timing.svg)

[WaveDrom 源文件](gtp_oserdes-timing.json)

字界已对齐。先传全零字，再传全一字，每格是一个串行位槽；字装载至线路的流水延迟未画入。

先发送全 0、全 1 验证有效输出位，再交替传 4’hD 和 4’h2。按约定的 LSB-first，串行位槽分别为 1,0,1,1 和 0,1,0,0。复位释放后以训练字确定字边界及流水延迟，再逐字对照两组不同的字。

[Logos IO GTP 指南](https://pangomicro.com/en/uploads/41390768_1711095922.pdf#page=179)

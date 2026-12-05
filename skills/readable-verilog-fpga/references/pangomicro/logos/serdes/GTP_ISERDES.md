# GTP_ISERDES · IDES4 输入串并转换

**适用目标**　pangomicro / Logos。第一代 Logos 的普通源同步 1:4 DDR 接收配置。DO 为 8 位总线，本模式使用 DO[7:4]，DO[3:0] 不作为本字载荷。

## 用途

在 I/O 侧用高速采样时钟接收一条串行数据线，再在字时钟域输出多个并行位。适合有转发时钟的接收接口；使用并行字前要确认采样相位、位序和字边界。

## 参数与连接

字时钟与高速时钟同源，高速钟为字钟的两倍。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_ISERDES
// Module Name: gtp_iserdes_example
// Description: Uses GTP_ISERDES for serial/parallel conversion.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_ISERDES.md
// Dependencies: GTP_ISERDES
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_ISERDES
// 模块名称: gtp_iserdes_example
// 模块说明: 在 I/O 侧用高速采样时钟接收一条串行数据线，再在字时钟域输出多个并行位。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_ISERDES.md
// 依赖文件: GTP_ISERDES
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_iserdes_example
(
	//-----------------串并转换-----------------//
	input wire i_serial_in,                     // DI：来自输入缓冲的单比特数据

	//----------------时钟与复位----------------//
	input wire i_fast_clk,                      // DESCLK：普通 IDES4 解串用高速时钟
	input wire i_word_clk,                      // RCLK：并行字在字时钟域输出
	input wire i_reset,                         // RST：高有效本地复位

	//-----------------串并转换-----------------//
	output wire [7:0] o_rx_bus                  // DO：8 位物理输出；本模式取高四位
);

	//--------------模块实例化区域--------------//
	// 字时钟与高速时钟同源，高速钟为字钟的两倍。
	GTP_ISERDES #(
		.ISERDES_MODE("IDES4")                  // 参数，选普通输入的 1:4 DDR 解串。
	)u_core(
		.DI(i_serial_in),                       // 1 位，来自输入缓冲的单比特数据。
		.DESCLK(i_fast_clk),                    // 1 位，普通 IDES4 解串用高速时钟。
		.ICLK(i_fast_clk),                      // 1 位，连接同源的输入采样时钟。
		.RCLK(i_word_clk),                      // 1 位，并行字在字时钟域输出。
		.WADDR(3'b000),                         // 3 位，普通模式不用存储接口写地址。
		.RADDR(3'b000),                         // 3 位，普通模式不用存储接口读地址。
		.RST(i_reset),                          // 1 位，高有效本地复位。
		.DO(o_rx_bus)                           // 8 位，8 位物理输出；本模式取高四位。
	);
endmodule
```

## 采样与边界

不得把高四位的第一个有效总线值默认视为已经对齐。若采样边沿在发送端翻转处，先通过相位/延迟将采样沿移至数据眼中心。

## 输入与预期

![本例时序](gtp_iserdes-timing.svg)

[WaveDrom 源文件](gtp_iserdes-timing.json)

字界已对齐。先传全零字，再传全一字，每格是一个串行位槽；字装载至线路的流水延迟未画入。

先发送全 0、全 1 验证有效输出位，再交替传 4’hD 和 4’h2。按约定的 LSB-first，串行位槽分别为 1,0,1,1 和 0,1,0,0。复位释放后以训练字确定字边界及流水延迟，再逐字对照两组不同的字。

[Logos IO GTP 指南](https://pangomicro.com/en/uploads/41390768_1711095922.pdf#page=179)

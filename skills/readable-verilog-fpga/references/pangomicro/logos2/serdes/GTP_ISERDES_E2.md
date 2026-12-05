# GTP_ISERDES_E2 · SDR1TO4 输入采样及字边界

**适用目标**　pangomicro / Logos2。本系列目标库声明的是 _E2。示例取 SDR 1:4、单 lane、无级联，普通网络模式；一字有四个单沿采样点。

## 用途

在 I/O 侧用高速采样时钟接收一条串行数据线，再在字时钟域输出多个并行位。适合有转发时钟的接收接口；使用并行字前要确认采样相位、位序和字边界。

## 参数与连接

高速采样/解串钟与字钟为同源 4:1，按所用 bank 的模板确定相位。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_ISERDES_E2
// Module Name: gtp_iserdes_e2_example
// Description: Uses GTP_ISERDES_E2 for serial/parallel conversion.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_ISERDES_E2.md
// Dependencies: GTP_ISERDES_E2
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_ISERDES_E2
// 模块名称: gtp_iserdes_e2_example
// 模块说明: 在 I/O 侧用高速采样时钟接收一条串行数据线，再在字时钟域输出多个并行位。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_ISERDES_E2.md
// 依赖文件: GTP_ISERDES_E2
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_iserdes_e2_example
(
	//-----------------串并转换-----------------//
	input wire i_serial_in,                     // DI：输入缓冲输出的单比特数据

	//----------------时钟与复位----------------//
	input wire i_sample_clk,                    // ICLK：输入级高速采样时钟
	input wire i_sample_clk_b,                  // ICLKB：互补采样时钟按所选 I/O 模板供给
	input wire i_des_clk,                       // DESCLK：解串高速时钟，与采样源保持规定相位
	input wire i_word_clk,                      // ICLKDIV：低速输出字时钟
	input wire i_reset,                         // RST：高有效复位

	//-----------------串并转换-----------------//
	output wire [7:0] o_rx_bus                  // DO：8 位物理总线，按所选 4 位模式和训练结果选择数据位
);

	//--------------模块实例化区域--------------//
	// 高速采样/解串钟与字钟为同源 4:1，按所用 bank 的模板确定相位。
	GTP_ISERDES_E2 #(
		.ISERDES_MODE("SDR1TO4"),               // 参数，在四个有效采样沿形成一个并行字。
		.CASCADE_MODE("MASTER"),                // 参数，单块工作，不使用从单元。
		.BITSLIP_EN("FALSE")                    // 参数，本例固定字边界，未启用位滑。
	)u_core(
		.DI(i_serial_in),                       // 1 位，输入缓冲输出的单比特数据。
		.ICLK(i_sample_clk),                    // 1 位，输入级高速采样时钟。
		.ICLKB(i_sample_clk_b),                 // 1 位，互补采样时钟按所选 I/O 模板供给。
		.DESCLK(i_des_clk),                     // 1 位，解串高速时钟，与采样源保持规定相位。
		.ICLKDIV(i_word_clk),                   // 1 位，低速输出字时钟。
		.OCLK(1'b0),                            // 1 位，普通输入模式不使用存储校准输出时钟。
		.ICE0(1'b1),                            // 1 位，第一时钟使能常开。
		.ICE1(1'b1),                            // 1 位，不用独立门控，第二使能同样置高。
		.RST(i_reset),                          // 1 位，高有效复位。
		.BITSLIP(1'b0),                         // 1 位，位滑功能关闭，输入保持无效。
		.ISHIFTIN0(1'b0),                       // 1 位，无级联前级，移位输入固定零。
		.ISHIFTIN1(1'b0),                       // 1 位，无级联前级，第二移位输入固定零。
		.IFIFO_WADDR(3'b0),                     // 3 位，普通模式不用输入 FIFO 写地址。
		.IFIFO_RADDR(3'b0),                     // 3 位，普通模式不用输入 FIFO 读地址。
		.DO(o_rx_bus),                          // 8 位，8 位物理总线，按所选 4 位模式和训练结果选择数据位。
		.ISHIFTOUT0(),                          // 1 位，不级联，无下一级接收。
		.ISHIFTOUT1()                           // 1 位，未使用第二级联输出。
	);
endmodule
```

## 采样与边界

同一并行字的采样点相隔一个高速周期。不要沿用无后缀 GTP_ISERDES 的 DO 位段。固定训练边界时用 walking-one 建位槽到 DO 的映射；运行时有任意字相位则需另行启用位滑/字对齐。

## 输入与预期

![本例时序](gtp_iserdes_e2-timing.svg)

[WaveDrom 源文件](gtp_iserdes_e2-timing.json)

字界已对齐。先传全零字，再传全一字，每格是一个串行位槽；字装载至线路的流水延迟未画入。

先发送全 0、全 1 验证有效输出位，再交替传 4’hD 和 4’h2。按约定的 LSB-first，连续四个单沿的串行位槽分别为 1,0,1,1 和 0,1,0,0。复位释放后以训练字确定字边界及流水延迟，再逐字对照两组不同的字。

[Logos2 GTP · ILOGIC/OLOGIC](https://www.pangomicro.com/en/uploads/67142089_1729131824.pdf#page=193)；器件归属按 PDS 2022.2-SP6.10 的对应系列 common/lib/gtp_lib.v 核对。

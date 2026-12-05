# OSERDESE2 源同步 4:1 发送

## 用途

在字时钟沿装入并行数据，再按高速时钟逐位送到输出管脚。适合源同步发送链路，让内部逻辑每次提供一个字，并由专用 I/O 电路完成位级发送。

## 端口与参数

在 7 Series 的 SelectIO 输出端，本例每个 CLKDIV 上升沿装入 4 位；CLK 在两个边沿发送，因此高速 CLK 的频率为 CLKDIV 的 2 倍。时钟需由同源、相位关系符合器件要求的网络提供。高速线侧接口按封装支持的 I/O 标准配置。

## 接线与时序

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: OSERDESE2
// Module Name: oserdese2_example
// Description: Uses OSERDESE2 for serial/parallel conversion.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: OSERDESE2.md
// Dependencies: OSERDESE2
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: OSERDESE2
// 模块名称: oserdese2_example
// 模块说明: 在字时钟沿装入并行数据，再按高速时钟逐位送到输出管脚。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: OSERDESE2.md
// 依赖文件: OSERDESE2
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module oserdese2_example
(
	//----------------时钟与复位----------------//
	input wire i_bit_clk,                       // CLK：高速发送时钟，每周期两个位槽
	input wire i_word_clk,                      // CLKDIV：装入并行字的低速时钟
	input wire i_reset,                         // RST：高有效复位，按本系列时钟要求释放

	//-----------------串并转换-----------------//
	input wire [3:0] i_tx_word,                 // 待串行化的发送字
	output wire o_serial_data                   // OQ：串行结果，送到实际管脚输出缓冲
);

	//--------------模块实例化区域--------------//
	// 单个 MASTER 将 4 位并行字送到同一输出引脚。
	OSERDESE2 #(
		.DATA_RATE_OQ("DDR"),                   // 参数，在高速 CLK 的两种边沿发送数据。
		.DATA_WIDTH(4),                         // 参数，每个 CLKDIV 周期装入 4 个数据位。
		.SERDES_MODE("MASTER"),                 // 参数，本例不做宽度级联，选择独立主单元。
		.DATA_RATE_TQ("SDR"),                   // 参数，三态通路采用单速配置，本例固定为驱动。
		.TRISTATE_WIDTH(1)                      // 参数，只配置一个三态控制位。
	)u_tx(
		.CLK(i_bit_clk),                        // 1 位，高速发送时钟，每周期两个位槽。
		.CLKDIV(i_word_clk),                    // 1 位，装入并行字的低速时钟。
		.RST(i_reset),                          // 1 位，高有效复位，按本系列时钟要求释放。
		.OCE(1'b1),                             // 1 位，数据输出使能常开，连续发字。
		.D1(i_tx_word[0]),                      // 1 位，本字第一个发送位。
		.D2(i_tx_word[1]),                      // 1 位，本字第二个位槽。
		.D3(i_tx_word[2]),                      // 1 位，本字第三个位槽。
		.D4(i_tx_word[3]),                      // 1 位，本字最后一个位槽。
		.D5(1'b0),                              // 1 位，4 位模式未用的第 5 个数据输入。
		.D6(1'b0),                              // 1 位，4 位模式未用的第 6 个数据输入。
		.D7(1'b0),                              // 1 位，4 位模式未用的第 7 个数据输入。
		.D8(1'b0),                              // 1 位，4 位模式未用的第 8 个数据输入。
		.SHIFTIN1(1'b0),                        // 1 位，无从单元，级联输入 1 固定为零。
		.SHIFTIN2(1'b0),                        // 1 位，无从单元，级联输入 2 固定为零。
		.T1(1'b0),                              // 1 位，单向输出保持驱动。
		.T2(1'b0),                              // 1 位，本配置未使用第二个三态输入。
		.T3(1'b0),                              // 1 位，本配置未使用第三个三态输入。
		.T4(1'b0),                              // 1 位，本配置未使用第四个三态输入。
		.TCE(1'b1),                             // 1 位，三态控制使能固定有效。
		.TBYTEIN(1'b0),                         // 1 位，未启用字节三态级联。
		.OQ(o_serial_data)                      // 1 位，串行结果，送到实际管脚输出缓冲。
	);
endmodule
```

## 输入与预期

按 UG471 图 3-18 的 D1～D4 出线顺序重绘。进入稳态后，取两个并行字 4’h9、4’hD，按 D1 为最低位观察 OQ。横轴从第一个有效位开始，不计装载延迟。

![4:1 DDR · 连续两个字](oserdes-ddr-word-order.svg)

[WaveDrom 源文件](oserdes-ddr-word-order.json)

可对照 [AMD UG471 图 3-18，4:1 DDR](https://docs.amd.com/api/khub/documents/IbGcnPFe6eF19RHma_Y~IA/content#page=172) 中 CLK、CLKDIV 和 OQ 的对应关系；本例固定三态控制，只列 OQ 数据位槽。

![本例时序](oserdese2-timing.svg)

[WaveDrom 源文件](oserdese2-timing.json)

字界已对齐。先传全零字，再传全一字，每格是一个串行位槽；字装载至线路的流水延迟未画入。

稳定释放复位后交替送 4'hD 和 4'h2，按确定的字起点观察四个高速边沿，应分别得到 1、0、1、1 和 0、1、0、0。用两种不对称字校准流水级和字边界，再检查连续传输。该结构只做有参考时钟的 I/O 串并转换；需要 CDR 或嵌入时钟编码时，要另外核对具体型号的专用 GT。

[UG953 OSERDESE2 原语与时序](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/OSERDESE2)

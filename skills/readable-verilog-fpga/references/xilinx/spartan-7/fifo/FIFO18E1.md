# FIFO18E1 · 7 系列 18 Kb 硬 FIFO 的同步读

**适用目标**　xilinx / Spartan-7。例子为共同时钟的普通读模式，每字 9 位（8 位数据和 1 位 parity）。用户只消费普通数据，parity 恒写 0。

## 用途

用 7 Series 的专用 FIFO 按写入顺序交付字节，空满标志用于阻止下溢和上溢。适合上下游访问节奏有短时差异、而消费者只需要队首数据的通路。

## 参数与连接

同一 clk 驱动两个时钟口，DO_REG=0 省去额外寄存级。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: FIFO18E1
// Module Name: fifo18e1_example
// Description: Uses FIFO18E1 for FIFO transfers.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: FIFO18E1.md
// Dependencies: FIFO18E1
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: FIFO18E1
// 模块名称: fifo18e1_example
// 模块说明: 用 7 Series 的专用 FIFO 按写入顺序交付字节，空满标志用于阻止下溢和上溢。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: FIFO18E1.md
// 依赖文件: FIFO18E1
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module fifo18e1_example
(
	//----------------时钟与复位----------------//
	input wire i_clk,                           // WRCLK：同步写时钟
	input wire i_reset,                         // RST：高有效 FIFO 复位，按手册满足脉宽和释放时序

	//------------------写端口------------------//
	input wire [7:0] i_wr_data,                 // 写请求提交的数据
	input wire i_push,                          // 请求追加一个字

	//------------------读端口------------------//
	input wire i_pop,                           // 请求取出队首字

	//-----------------队列事务-----------------//
	output wire o_full,                         // FULL：满时阻止写入
	output wire o_empty,                        // EMPTY：空时停止弹出
	output wire o_write_error,                  // WRERR：诊断满写，应保持无错误
	output wire o_read_error,                   // RDERR：诊断空读，应保持无错误

	//------------------读端口------------------//
	output wire [7:0] o_rd_data                 // 读通路返回的数据
);

	//-----------------其他信号-----------------//
	// 保留原语完整读总线，用户端取相应的有效位。
	wire [31:0] q_bus;                          // 包含逻辑读出值的物理宽度总线

	//--------------模块实例化区域--------------//
	// 同一 i_clk 驱动两个时钟口，DO_REG=0 省去额外寄存级。
	FIFO18E1 #(
		.DATA_WIDTH(9),                         // 参数，每字为 8 数据位和 1 parity 位。
		.FIFO_MODE("FIFO18"),                   // 参数，18 Kb 常规端口，未使用 36 位扩宽模式。
		.EN_SYN("TRUE"),                        // 参数，RDCLK 和 WRCLK 连接同一时钟。
		.DO_REG(0),                             // 参数，本例同步模式不加额外输出寄存级；双时钟配置不能沿用此值。
		.FIRST_WORD_FALL_THROUGH("FALSE")       // 参数，普通读模式，先读请求再取数据。
	)u_core(
		.WRCLK(i_clk),                          // 1 位，同步写时钟。
		.RDCLK(i_clk),                          // 1 位，读时钟连接相同网络。
		.RST(i_reset),                          // 1 位，高有效 FIFO 复位，按手册满足脉宽和释放时序。
		.RSTREG(1'b0),                          // 1 位，未启用额外输出寄存器复位。
		.REGCE(1'b1),                           // 1 位，输出级时钟使能固定有效。
		.DI({24'b0, i_wr_data}),                // 32 位，32 位物理口，使用低 8 位。
		.DIP(4'b0000),                          // 4 位，用户不存储 parity 数据。
		.WREN(i_push && !o_full),               // 1 位，仅在未满时接收。
		.RDEN(i_pop && !o_empty),               // 1 位，只读取存在的队首。
		.DO(q_bus),                             // 32 位，32 位普通输出，本例检查低 8 位。
		.DOP(),                                 // 4 位，不消费 parity，输出留空。
		.EMPTY(o_empty),                        // 1 位，空时停止弹出。
		.FULL(o_full),                          // 1 位，满时阻止写入。
		.WRERR(o_write_error),                  // 1 位，诊断满写，应保持无错误。
		.RDERR(o_read_error)                    // 1 位，诊断空读，应保持无错误。
	);

	//---------------输出信号连线---------------//
	// 从物理读总线截取逻辑数据字。
	assign o_rd_data = q_bus[7:0];
endmodule
```

## 采样与边界

复位时不给 WREN/RDEN，按手册在时钟运行时完成复位序列。不同钟请改用 EN_SYN=FALSE，按原语限制启用输出寄存器并重新确定读返回拍。

## 输入与预期

![本例时序](fifo18e1-timing.svg)

[WaveDrom 源文件](fifo18e1-timing.json)

写入 A5、3C 后等非空，再发两个读请求。列为有效事件，跨时钟的等待间隔省略；读值在各自返回有效时观察。

先分别写 12 和 A7，等 EMPTY=0；拉 RDEN 两个合法读沿，沿后依次观察 q_bus[7:0]。停止请求后确认队列空、没有多交付。

[AMD UG953 · FIFO18E1](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/FIFO18E1)

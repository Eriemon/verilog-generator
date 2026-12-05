# XPM_FIFO_SYNC · 单时钟 FWFT 队列和反压

**适用目标**　xilinx / Zynq UltraScale+ MPSoC。深度 32、每字 8 位、FWFT。该宏的读写都在 wr_clk 下进行。empty 撤销且读侧复位忙结束后，dout 才可作为队首。

## 用途

在同一时钟域内吸收上下游短时吞吐差异。适合需要用 ready/valid 连接消费者的队列，本例使用首字预显，让消费者在接受沿前看到队首数据。

## 参数与连接

din、dout 各 8 位。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: XPM_FIFO_SYNC
// Module Name: xpm_fifo_sync_example
// Description: Uses xpm_fifo_sync for FIFO transfers.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: XPM_FIFO_SYNC.md
// Dependencies: xpm_fifo_sync
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: XPM_FIFO_SYNC
// 模块名称: xpm_fifo_sync_example
// 模块说明: 在同一时钟域内吸收上下游短时吞吐差异。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: XPM_FIFO_SYNC.md
// 依赖文件: xpm_fifo_sync
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module xpm_fifo_sync_example
(
	//----------------时钟与复位----------------//
	input wire i_clk,                           // wr_clk：单一时钟，读写共用
	input wire i_reset,                         // rst：按写时钟复位，busy 期间屏蔽访问

	//-----------------入队接口-----------------//
	input wire i_in_valid,                      // 输入数据有效
	input wire [7:0] i_in_byte,                 // din：8 位输入，写沿取样

	//-----------------出队接口-----------------//
	input wire i_out_ready,                     // 下游允许取走一个字

	//-----------------队列事务-----------------//
	output wire o_full,                         // full：满标志，禁止继续写
	output wire o_empty,                        // empty：高时没有可消费的首字

	//------------------写端口------------------//
	output wire o_wr_busy,                      // wr_rst_busy：写侧复位操作在途

	//------------------读端口------------------//
	output wire o_rd_busy,                      // rd_rst_busy：读侧复位操作在途

	//-----------------出队接口-----------------//
	output wire [7:0] o_out_byte                // dout：在非空且复位完成时有效
);

	//--------------模块实例化区域--------------//
	// din、dout 各 8 位。
	xpm_fifo_sync #(
		.FIFO_WRITE_DEPTH(32),                  // 参数，可配置写深度为 32 字。
		.WRITE_DATA_WIDTH(8),                   // 参数，写入一个字节。
		.READ_DATA_WIDTH(8),                    // 参数，读出一个字节。
		.READ_MODE("fwft"),                     // 参数，预先展示首字。
		.FIFO_READ_LATENCY(0)                   // 参数，FWFT 对应的输出延迟设置。
	)u_core(
		.wr_clk(i_clk),                         // 1 位，单一时钟，读写共用。
		.rst(i_reset),                          // 1 位，按写时钟复位，busy 期间屏蔽访问。
		.wr_en(i_in_valid && !o_full && !o_wr_busy), // 1 位，仅接收实际可写的数据。
		.din(i_in_byte),                        // 8 位，8 位输入，写沿取样。
		.full(o_full),                          // 1 位，满标志，禁止继续写。
		.wr_rst_busy(o_wr_busy),                // 1 位，写侧复位操作在途。
		.rd_en(i_out_ready && !o_empty && !o_rd_busy), // 1 位，下游能接收时消费队首。
		.dout(o_out_byte),                      // 8 位，在非空且复位完成时有效。
		.empty(o_empty),                        // 1 位，高时没有可消费的首字。
		.rd_rst_busy(o_rd_busy),                // 1 位，读侧复位操作在途。
		.sleep(1'b0),                           // 1 位，正常工作，禁止休眠。
		.injectsbiterr(1'b0),                   // 1 位，未启用 ECC 注错。
		.injectdbiterr(1'b0)                    // 1 位，未启用双错注入。
	);
endmodule
```

## 采样与边界

用户 out_valid=!empty && !rd_busy；即使输入已成功写入，也须等输出 out_valid。下游暂停期间 rd_en 必须为零。

## 输入与预期

![本例时序](xpm_fifo_sync-timing.svg)

[WaveDrom 源文件](xpm_fifo_sync-timing.json)

队列已有 A5、3C。观察连续读沿之前的 FWFT 队首，最后一个有效字在第三沿消费。

写入 11、22，等 out_valid 后连续三拍保持 out_ready=0，out_byte 应为 11。随后接受两笔，依次取 11、22；下一次呈现的数据须再由 out_valid 判定。

[AMD 7 系列 XPM 库](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/Xilinx-Parameterized-Macros) · [AMD Versal AI Core XPM 库](https://docs.amd.com/r/en-US/ug1353-versal-architecture-ai-libraries/Xilinx-Parameterized-Macros) · [宏参数与端口](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries/XPM_FIFO_SYNC)

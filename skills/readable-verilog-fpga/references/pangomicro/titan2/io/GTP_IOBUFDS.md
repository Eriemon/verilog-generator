# GTP_IOBUFDS

**适用目标**　Pango Titan2 / io。

本例使用差分对。在引脚约束中绑定封装焊盘并设置与对端及 bank 电压相符的 I/O 标准。

## 用途

让同一组管脚在发送和接收之间换向，并将管脚实际电平回读到逻辑。适合共享数据线，切换方向时须给双方留出释放时间。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_IOBUFDS
// Module Name: gtp_iobufds_example
// Description: Uses GTP_IOBUFDS for pin buffering.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_IOBUFDS.md
// Dependencies: GTP_IOBUFDS
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_IOBUFDS
// 模块名称: gtp_iobufds_example
// 模块说明: 让同一组管脚在发送和接收之间换向，并将管脚实际电平回读到逻辑。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_IOBUFDS.md
// 依赖文件: GTP_IOBUFDS
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_iobufds_example
(
	//---------------管脚缓冲接口---------------//
	output wire o_rx,                           // O：逻辑侧接收焊盘电平
	inout wire io_pad_p,                        // IO：共享焊盘，释放时可由外部驱动
	inout wire io_pad_n,                        // IOB：差分共享焊盘负端
	input wire i_tx,                            // I：逻辑侧发送数据
	input wire i_release                        // T：高电平关闭输出驱动，交还线路
);

	//--------------模块实例化区域--------------//
	// GTP_IOBUFDS：让同一组管脚在发送和接收之间换向，并将管脚实际电平回读到逻辑。
	GTP_IOBUFDS #(
		.IOSTANDARD("DEFAULT")                  // 参数，电气标准由本工程的管脚约束确定。
	)u_core(
		.O(o_rx),                               // 1 位，逻辑侧接收焊盘电平。
		.IO(io_pad_p),                          // 1 位，共享焊盘，释放时可由外部驱动。
		.IOB(io_pad_n),                         // 1 位，差分共享焊盘负端。
		.I(i_tx),                               // 1 位，逻辑侧发送数据。
		.T(i_release)                           // 1 位，高电平关闭输出驱动，交还线路。
	);
endmodule
```

## 输入与预期

前两格由 FPGA 发 0、1，后两格释放，由外部驱动 0、1，读取 o_rx。双方须留出换向时间。

![本例时序](gtp_iobufds-timing.svg) · [时序图源文件](gtp_iobufds-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_IOBUFDS.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

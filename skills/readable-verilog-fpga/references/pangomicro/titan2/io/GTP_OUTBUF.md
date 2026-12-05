# GTP_OUTBUF

**适用目标**　Pango Titan2 / io。

本例使用单端管脚。在引脚约束中绑定封装焊盘并设置与对端及 bank 电压相符的 I/O 标准。

## 用途

将内部逻辑电平持续驱动到单端输出管脚。适合由本设备独占驱动的控制线或数据线。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_OUTBUF
// Module Name: gtp_outbuf_example
// Description: Uses GTP_OUTBUF for pin buffering.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_OUTBUF.md
// Dependencies: GTP_OUTBUF
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_OUTBUF
// 模块名称: gtp_outbuf_example
// 模块说明: 将内部逻辑电平持续驱动到单端输出管脚。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_OUTBUF.md
// 依赖文件: GTP_OUTBUF
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_outbuf_example
(
	//---------------管脚缓冲接口---------------//
	output wire o_pad,                          // O：驱动封装管脚
	input wire i_tx                             // I：逻辑侧发送数据
);

	//--------------模块实例化区域--------------//
	// GTP_OUTBUF：将内部逻辑电平持续驱动到单端输出管脚。
	GTP_OUTBUF #(
		.IOSTANDARD("DEFAULT")                  // 参数，电气标准由本工程的管脚约束确定。
	)u_core(
		.O(o_pad),                              // 1 位，驱动封装管脚。
		.I(i_tx)                                // 1 位，逻辑侧发送数据。
	);
endmodule
```

## 输入与预期

先驱动 0 和 1。输出每次随输入更新。

![本例时序](gtp_outbuf-timing.svg) · [时序图源文件](gtp_outbuf-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_OUTBUF.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

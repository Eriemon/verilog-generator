# GTP_INBUF

**适用目标**　Pango Titan2 / io。

本例使用单端管脚。在引脚约束中绑定封装焊盘并设置与对端及 bank 电压相符的 I/O 标准。

## 用途

把单端输入管脚的电平送入 FPGA 逻辑。适合需要显式绑定输入缓冲、并按板级电压配置该 I/O bank 的外部状态或数据信号。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_INBUF
// Module Name: gtp_inbuf_example
// Description: Uses GTP_INBUF for pin buffering.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_INBUF.md
// Dependencies: GTP_INBUF
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_INBUF
// 模块名称: gtp_inbuf_example
// 模块说明: 把单端输入管脚的电平送入 FPGA 逻辑。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_INBUF.md
// 依赖文件: GTP_INBUF
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_inbuf_example
(
	//---------------管脚缓冲接口---------------//
	output wire o_rx,                           // O：逻辑侧接收焊盘电平
	input wire i_pad                            // I：板侧接收输入
);

	//--------------模块实例化区域--------------//
	// GTP_INBUF：把单端输入管脚的电平送入 FPGA 逻辑。
	GTP_INBUF #(
		.IOSTANDARD("DEFAULT")                  // 参数，电气标准由本工程的管脚约束确定。
	)u_core(
		.O(o_rx),                               // 1 位，逻辑侧接收焊盘电平。
		.I(i_pad)                               // 1 位，板侧接收输入。
	);
endmodule
```

## 输入与预期

驱动稳定的 0、1、0、1，逻辑侧跟随输入。

![本例时序](gtp_inbuf-timing.svg) · [时序图源文件](gtp_inbuf-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_INBUF.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

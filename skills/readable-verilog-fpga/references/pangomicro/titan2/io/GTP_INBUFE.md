# GTP_INBUFE

**适用目标**　Pango Titan2 / io。

本例使用单端管脚。在引脚约束中绑定封装焊盘并设置与对端及 bank 电压相符的 I/O 标准。

## 用途

接收单端输入，并通过使能控制输入缓冲的工作状态。适合管脚只在特定接收时段使用的接口。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_INBUFE
// Module Name: gtp_inbufe_example
// Description: Uses GTP_INBUFE for pin buffering.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_INBUFE.md
// Dependencies: GTP_INBUFE
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_INBUFE
// 模块名称: gtp_inbufe_example
// 模块说明: 接收单端输入，并通过使能控制输入缓冲的工作状态。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_INBUFE.md
// 依赖文件: GTP_INBUFE
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_inbufe_example
(
	//---------------管脚缓冲接口---------------//
	output wire o_rx,                           // O：逻辑侧接收焊盘电平
	input wire i_pad                            // I：板侧接收输入
);

	//--------------模块实例化区域--------------//
	// GTP_INBUFE：接收单端输入，并通过使能控制输入缓冲的工作状态。
	GTP_INBUFE #(
		.IOSTANDARD("DEFAULT")                  // 参数，电气标准由本工程的管脚约束确定。
	)u_core(
		.O(o_rx),                               // 1 位，逻辑侧接收焊盘电平。
		.EN(1'b1),                              // 1 位，启用输入缓冲。
		.I(i_pad)                               // 1 位，板侧接收输入。
	);
endmodule
```

## 输入与预期

驱动稳定的 0、1、0、1，逻辑侧跟随输入。

![本例时序](gtp_inbufe-timing.svg) · [时序图源文件](gtp_inbufe-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_INBUFE.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

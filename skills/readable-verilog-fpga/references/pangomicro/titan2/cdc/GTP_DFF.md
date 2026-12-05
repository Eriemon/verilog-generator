# GTP_DFF

**适用目标**　Pango Titan2 / cdc。

两颗同域时钟的触发器串联。实现后检查第一级仅驱动第二级，检查相邻布局及 CDC 报告。本例适用于可保持多个目的时钟周期的电平。

## 用途

在时钟沿保存一位状态。本例把两颗触发器串联，让异步输入的稳定电平进入目的域，业务逻辑只消费第二级输出。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_DFF
// Module Name: gtp_dff_example
// Description: Uses GTP_DFF for clock-domain crossing.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_DFF.md
// Dependencies: GTP_DFF
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_DFF
// 模块名称: gtp_dff_example
// 模块说明: 在时钟沿保存一位状态。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_DFF.md
// 依赖文件: GTP_DFF
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_dff_example
(
	//-----------------跨域传输-----------------//
	input wire i_level,                         // D：源域稳定单比特电平

	//----------------目的时钟域----------------//
	input wire i_dst_clk,                       // CLK：目的域采样沿

	//-----------------跨域传输-----------------//
	output wire o_level                         // Q：目的域业务使用该级输出
);

	//-----------------其他信号-----------------//
	// 第一级异步采样值仅供后续同步级使用。
	wire meta;                                  // 同步器第一级样本

	//--------------模块实例化区域--------------//
	// GTP_DFF：在时钟沿保存一位状态。
	GTP_DFF #(
		.INIT(1'b0),                            // 参数，寄存器初态为低。
		.GRS_EN("TRUE")                         // 参数，响应芯片全局复位。
	)u_meta(
		.Q(meta),                               // 1 位，第一级采样，仅驱动第二级。
		.D(i_level),                            // 1 位，源域稳定单比特电平。
		.CLK(i_dst_clk)                         // 1 位，目的域采样沿。
	);

	// GTP_DFF：在时钟沿保存一位状态。
	GTP_DFF #(
		.INIT(1'b0),                            // 参数，寄存器初态为低。
		.GRS_EN("TRUE")                         // 参数，响应芯片全局复位。
	)u_sync(
		.Q(o_level),                            // 1 位，目的域业务使用该级输出。
		.D(meta),                               // 1 位，只接第一级输出。
		.CLK(i_dst_clk)                         // 1 位，目的域采样沿。
	);
endmodule
```

## 输入与预期

初态为 0。源在第二个目的上升沿之前稳定拉高。理想仿真中第二沿后 meta 变高，第三沿后 o_level 变高；贴近边沿的异步输入在硬件中可能延后。

![本例时序](gtp_dff-timing.svg) · [时序图源文件](gtp_dff-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_DFF.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

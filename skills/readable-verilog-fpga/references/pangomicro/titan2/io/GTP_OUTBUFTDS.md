# GTP_OUTBUFTDS

**适用目标**　Pango Titan2 / io。

本例使用差分对。在引脚约束中绑定封装焊盘并设置与对端及 bank 电压相符的 I/O 标准。

## 用途

在发送阶段驱动外部线路，在交接阶段将输出置为高阻。适合需要撤销驱动的共享线路，单端或差分版本取决于板级连接。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_OUTBUFTDS
// Module Name: gtp_outbuftds_example
// Description: Uses GTP_OUTBUFTDS for pin buffering.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_OUTBUFTDS.md
// Dependencies: GTP_OUTBUFTDS
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_OUTBUFTDS
// 模块名称: gtp_outbuftds_example
// 模块说明: 在发送阶段驱动外部线路，在交接阶段将输出置为高阻。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_OUTBUFTDS.md
// 依赖文件: GTP_OUTBUFTDS
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_outbuftds_example
(
	//---------------管脚缓冲接口---------------//
	output wire o_pad_p,                        // O：驱动封装管脚
	output wire o_pad_n,                        // OB：差分输出负端，与正端互补
	input wire i_tx,                            // I：逻辑侧发送数据
	input wire i_release                        // T：高电平关闭输出驱动，交还线路
);

	//--------------模块实例化区域--------------//
	// GTP_OUTBUFTDS：在发送阶段驱动外部线路，在交接阶段将输出置为高阻。
	GTP_OUTBUFTDS #(
		.IOSTANDARD("DEFAULT")                  // 参数，电气标准由本工程的管脚约束确定。
	)u_core(
		.O(o_pad_p),                            // 1 位，驱动封装管脚。
		.OB(o_pad_n),                           // 1 位，差分输出负端，与正端互补。
		.I(i_tx),                               // 1 位，逻辑侧发送数据。
		.T(i_release)                           // 1 位，高电平关闭输出驱动，交还线路。
	);
endmodule
```

## 输入与预期

先驱动 0 和 1。后两格拉高 i_release，无外部驱动时焊盘应为 Z。

![本例时序](gtp_outbuftds-timing.svg) · [时序图源文件](gtp_outbuftds-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_OUTBUFTDS.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

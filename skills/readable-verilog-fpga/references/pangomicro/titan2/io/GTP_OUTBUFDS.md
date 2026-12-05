# GTP_OUTBUFDS

**适用目标**　Pango Titan2 / io。

本例使用差分对。在引脚约束中绑定封装焊盘并设置与对端及 bank 电压相符的 I/O 标准。

## 用途

将内部的一位发送数据转换为一对互补输出。适合需要持续驱动外部差分接收端的普通 I/O 通路。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_OUTBUFDS
// Module Name: gtp_outbufds_example
// Description: Uses GTP_OUTBUFDS for pin buffering.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_OUTBUFDS.md
// Dependencies: GTP_OUTBUFDS
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_OUTBUFDS
// 模块名称: gtp_outbufds_example
// 模块说明: 将内部的一位发送数据转换为一对互补输出。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_OUTBUFDS.md
// 依赖文件: GTP_OUTBUFDS
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_outbufds_example
(
	//---------------管脚缓冲接口---------------//
	output wire o_pad_p,                        // O：驱动封装管脚
	output wire o_pad_n,                        // OB：差分输出负端，与正端互补
	input wire i_tx                             // I：逻辑侧发送数据
);

	//--------------模块实例化区域--------------//
	// GTP_OUTBUFDS：将内部的一位发送数据转换为一对互补输出。
	GTP_OUTBUFDS #(
		.IOSTANDARD("DEFAULT")                  // 参数，电气标准由本工程的管脚约束确定。
	)u_core(
		.O(o_pad_p),                            // 1 位，驱动封装管脚。
		.OB(o_pad_n),                           // 1 位，差分输出负端，与正端互补。
		.I(i_tx)                                // 1 位，逻辑侧发送数据。
	);
endmodule
```

## 输入与预期

先驱动 0 和 1。输出每次随输入更新。

![本例时序](gtp_outbufds-timing.svg) · [时序图源文件](gtp_outbufds-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_OUTBUFDS.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

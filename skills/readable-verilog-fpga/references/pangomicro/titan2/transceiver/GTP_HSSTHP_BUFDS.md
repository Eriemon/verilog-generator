# GTP_HSSTHP_BUFDS

**适用目标**　Pango Titan2 / transceiver。

用 HSSTHP 专用差分参考钟管脚接入收发器。REFCLK_OUTP 接同一收发器组允许的参考钟输入；PMA_REFCLK_TO_FABRIC 是引出给 fabric 的独立支路。完整串行链路还包括 GTP_HSSTHP_HPLL、GTP_HSSTHP_LANE 及按线速率配置的复位逻辑。

## 用途

将板上的差分参考时钟从专用管脚送到高速收发器的时钟资源。适合为收发器 PLL 提供参考源，选择时需核对目标通道与参考钟管脚的物理连接。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_HSSTHP_BUFDS
// Module Name: gtp_hssthp_bufds_example
// Description: Uses GTP_HSSTHP_BUFDS for transceiver clock or status handling.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_HSSTHP_BUFDS.md
// Dependencies: GTP_HSSTHP_BUFDS
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_HSSTHP_BUFDS
// 模块名称: gtp_hssthp_bufds_example
// 模块说明: 将板上的差分参考时钟从专用管脚送到高速收发器的时钟资源。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_HSSTHP_BUFDS.md
// 依赖文件: GTP_HSSTHP_BUFDS
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_hssthp_bufds_example
(
	//----------------收发器接口----------------//
	input wire i_ref_p,                         // PAD_REFCLKP：来自板级差分振荡器的正端
	input wire i_ref_n,                         // PAD_REFCLKN：同一参考钟对的负端
	output wire o_hpll_ref,                     // REFCLK_OUTP：专用参考钟通路
	output wire o_fabric_ref                    // PMA_REFCLK_TO_FABRIC：从 PMA 引出至 fabric 的时钟
);

	//--------------模块实例化区域--------------//
	// GTP_HSSTHP_BUFDS：将板上的差分参考时钟从专用管脚送到高速收发器的时钟资源。
	GTP_HSSTHP_BUFDS #(
		.PMA_CFG_COMMPOWERUP("ON"),             // 参数，使公共模块上电。
		.PMA_REG_REFCLK_FAB("REFCLK")           // 参数，fabric 输出选取参考钟。
	)u_core(
		.COM_POWERDOWN(1'b0),                   // 1 位，不请求公共模块掉电。
		.PAD_REFCLKP(i_ref_p),                  // 1 位，来自板级差分振荡器的正端。
		.PAD_REFCLKN(i_ref_n),                  // 1 位，同一参考钟对的负端。
		.REFCLK_OUTP(o_hpll_ref),               // 1 位，专用参考钟通路。
		.PMA_REFCLK_TO_FABRIC(o_fabric_ref)     // 1 位，从 PMA 引出至 fabric 的时钟。
	);
endmodule
```

## 输入与预期

公共电源开启后，驱动互补的参考钟。波形仅展示管脚激励；分别核对 HPLL 的参考源选择及 fabric 的频率，完成 HPLL 锁定和 lane 复位后再观察有效数据。专用端口的时间模型见 HSSTHP 仿真库。

![本例时序](gtp_hssthp_bufds-timing.svg) · [时序图源文件](gtp_hssthp_bufds-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_HSSTHP_BUFDS.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

# GTP_CLKBUFGMUX_E2

**适用目标**　pangomicro/titan2 / clock。

在两路持续振荡的时钟之间切换全局时钟源。若时钟会停振，需要另外设计并验证 DETECT_CLK 状态。

## 用途

把两路时钟中的一路切换到同一条全局网络，例如运行中切换工作参考源。本例要求切换期间两个输入时钟都保持运行。

## 完整示例

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_CLKBUFGMUX_E2
// Module Name: gtp_clkbufgmux_e2_example
// Description: Uses GTP_CLKBUFGMUX_E2 for clock management.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_CLKBUFGMUX_E2.md
// Dependencies: GTP_CLKBUFGMUX_E2
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_CLKBUFGMUX_E2
// 模块名称: gtp_clkbufgmux_e2_example
// 模块说明: 把两路时钟中的一路切换到同一条全局网络，例如运行中切换工作参考源。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_CLKBUFGMUX_E2.md
// 依赖文件: GTP_CLKBUFGMUX_E2
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_clkbufgmux_e2_example
(
	//----------------时钟与复位----------------//
	input wire i_clk0,                          // CLKIN0：切换前的运行时钟
	input wire i_clk1,                          // CLKIN1：待切入的运行时钟

	//-----------------时钟管理-----------------//
	input wire i_select,                        // SEL：低选 CLKIN0，高选 CLKIN1

	//----------------时钟与复位----------------//
	output wire o_clk                           // CLKOUT：切换后的全局时钟
);

	//--------------模块实例化区域--------------//
	// GTP_CLKBUFGMUX_E2：把两路时钟中的一路切换到同一条全局网络，例如运行中切换工作参考源。
	GTP_CLKBUFGMUX_E2 #(
		.INIT_SEL("CLK0"),                      // 参数，上电初始选输入 0。
		.TRIGGER_MODE("NEGEDGE")                // 参数，在下降沿控制切换。
	)u_core(
		.CLKIN0(i_clk0),                        // 1 位，切换前的运行时钟。
		.CLKIN1(i_clk1),                        // 1 位，待切入的运行时钟。
		.DETECT_CLK0(1'b1),                     // 1 位，本例保证 CLKIN0 一直运行。
		.DETECT_CLK1(1'b1),                     // 1 位，本例保证 CLKIN1 一直运行。
		.SEL(i_select),                         // 1 位，低选 CLKIN0，高选 CLKIN1。
		.CLKOUT(o_clk)                          // 1 位，切换后的全局时钟。
	);
endmodule
```

## 输入与预期

初始选择 0，确认稳态输出频率等于 CLKIN0。再拉高 SEL，等待切换完成后确认输出周期等于 CLKIN1。图中只标选择关系，不固定切换等待时间。

![本例时序](gtp_clkbufgmux_e2-timing.svg) · [时序图源文件](gtp_clkbufgmux_e2-timing.json)

[Pango Titan2 原语指南 UG050007 入口](https://www.pangomicro.com/en/product/titan_family/194.html) · [Logos2 原语指南](https://www.pangomicro.com/en/uploads/67142089_1729131824.pdf)

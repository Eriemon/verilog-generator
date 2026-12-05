# RCOSC_1MHZ

**适用目标**　microsemi/smartfusion2 / oscillator。

1 MHz 标称内部 RC 时钟。配套的 FAB 宏完成振荡器到 fabric 的连接，用户模块无需板级输入时钟。

## 用途

将片内标称 1 MHz 的 RC 时钟经配套 FAB 宏送给逻辑。适合低速管理、启动计数等能容忍 RC 频率偏差的功能。

## 完整示例

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: RCOSC_1MHZ
// Module Name: rcosc_1mhz_example
// Description: Uses RCOSC_1MHZ, RCOSC_1MHZ_FAB for clock generation.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: RCOSC_1MHZ.md
// Dependencies: RCOSC_1MHZ, RCOSC_1MHZ_FAB
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: RCOSC_1MHZ
// 模块名称: rcosc_1mhz_example
// 模块说明: 将片内标称 1 MHz 的 RC 时钟经配套 FAB 宏送给逻辑。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: RCOSC_1MHZ.md
// 依赖文件: RCOSC_1MHZ、RCOSC_1MHZ_FAB
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module rcosc_1mhz_example
(
	//----------------时钟与复位----------------//
	output wire o_clk                           // CLKOUT：进入 fabric 供逻辑使用
);

	//-----------------其他信号-----------------//
	// 内部振荡器的输出接至时钟缓冲器。
	wire osc_raw;                               // 内部振荡器的输出接至时钟缓冲器

	//--------------模块实例化区域--------------//
	// RCOSC_1MHZ：将片内标称 1 MHz 的 RC 时钟经配套 FAB 宏送给逻辑。
	RCOSC_1MHZ u_rc(
		.CLKOUT(osc_raw)                        // 1 位，低频 RC 振荡器的专用输出。
	);

	// RCOSC_1MHZ_FAB：将片内标称 1 MHz 的 RC 时钟经配套 FAB 宏送给逻辑。
	RCOSC_1MHZ_FAB u_fabric(
		.A(osc_raw),                            // 1 位，直接连接振荡器的专用输出。
		.CLKOUT(o_clk)                          // 1 位，进入 fabric 供逻辑使用。
	);
endmodule
```

## 输入与预期

在振荡器进入稳态后统计多个 o_clk 周期，按器件数据手册核对频率容差。下图仅示意连续脉冲。

![本例时序](rcosc_1mhz-timing.svg) · [WaveDrom 源文件](rcosc_1mhz-timing.json)

[Microchip SmartFusion2 / IGLOO2 Macro Library Guide，RCOSC_1MHZ 与 FAB 宏](https://ww1.microchip.com/downloads/aemdocuments/documents/fpga/core-docs/Libero/2021_1/Tool/sf2_mlg.pdf#page=65)

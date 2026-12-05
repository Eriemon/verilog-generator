# SB_HFOSC

**适用目标**　lattice/ice40-ultraplus / oscillator。

使用 iCE40 UltraPlus 内部高频 RC 振荡器。关闭修调，采用默认工厂设置。

## 用途

用 iCE40 UltraPlus 的内部高频 RC 振荡器及分频器提供本地时钟。适合希望省去外部晶振的控制逻辑，应给上电起振留出时间。

## 完整示例

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: SB_HFOSC
// Module Name: sb_hfosc_example
// Description: Uses SB_HFOSC for clock generation.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: SB_HFOSC.md
// Dependencies: SB_HFOSC
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: SB_HFOSC
// 模块名称: sb_hfosc_example
// 模块说明: 用 iCE40 UltraPlus 的内部高频 RC 振荡器及分频器提供本地时钟。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: SB_HFOSC.md
// 依赖文件: SB_HFOSC
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module sb_hfosc_example
(
	//----------------振荡器控制----------------//
	input wire i_power,                         // CLKHFPU：高有效，先开启振荡器电源
	input wire i_enable,                        // CLKHFEN：稳定后拉高，送出振荡时钟

	//----------------时钟与复位----------------//
	output wire o_clk                           // CLKHF：本例标称 12 MHz
);

	//--------------模块实例化区域--------------//
	// SB_HFOSC：用 iCE40 UltraPlus 的内部高频 RC 振荡器及分频器提供本地时钟。
	SB_HFOSC #(
		.CLKHF_DIV("0b10")                      // 参数，48 MHz 标称振荡频率除以 4。
	)u_core(
		.CLKHFPU(i_power),                      // 1 位，高有效，先开启振荡器电源。
		.CLKHFEN(i_enable),                     // 1 位，稳定后拉高，送出振荡时钟。
		.CLKHF(o_clk)                           // 1 位，本例标称 12 MHz。
	);
endmodule
```

## 输入与预期

先拉高 CLKHFPU，CLKHFEN 保持低至少 100 μs，再使能输出。图中省略上电等待，只画稳态使能窗口；频率允许器件数据手册规定的偏差。

![本例时序](sb_hfosc-timing.svg) · [WaveDrom 源文件](sb_hfosc-timing.json)

[Lattice SiliconBlue Technology Library，iCE40 UltraPlus 专用宏](https://www.latticesemi.com/-/media/LatticeSemi/Documents/TechnicalBriefs/SBTICETechnologyLibrary201612.ashx?document_id=51997#page=162)

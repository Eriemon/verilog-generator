# GTP_OSC_E4

**适用目标**　pangomicro/logos2 / oscillator。

提供无需外部参考的片内时钟。确切频率和容差取决于具体器件及工作条件。

## 用途

使用芯片内部振荡器给片内逻辑供钟。适合板级参考钟尚未就绪时的启动控制，或能容忍器件振荡频率偏差的低精度计数。

## 完整示例

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_OSC_E4
// Module Name: gtp_osc_e4_example
// Description: Uses GTP_OSC_E4 for clock generation.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_OSC_E4.md
// Dependencies: GTP_OSC_E4
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_OSC_E4
// 模块名称: gtp_osc_e4_example
// 模块说明: 使用芯片内部振荡器给片内逻辑供钟。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_OSC_E4.md
// 依赖文件: GTP_OSC_E4
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_osc_e4_example
(
	//----------------振荡器控制----------------//
	input wire i_disable,                       // EN_N：低有效，启用片内振荡器

	//----------------时钟与复位----------------//
	output wire o_clk                           // CLKOUT：经内部振荡路径输出的时钟
);

	//--------------模块实例化区域--------------//
	// GTP_OSC_E4：使用芯片内部振荡器给片内逻辑供钟。
	GTP_OSC_E4 u_core(
		.EN_N(i_disable),                       // 1 位，低有效，启用片内振荡器。
		.CLKOUT(o_clk)                          // 1 位，经内部振荡路径输出的时钟。
	);
endmodule
```

## 输入与预期

先使能并等待起振，再连续观察多个周期。图仅画使能稳定后的时钟；停止和重启时不要假定首沿位置。

![本例时序](gtp_osc_e4-timing.svg) · [WaveDrom 源文件](gtp_osc_e4-timing.json)

[Pango Titan2 原语指南 UG050007 入口](https://www.pangomicro.com/en/product/titan_family/194.html) · [Logos2 原语指南](https://www.pangomicro.com/en/uploads/67142089_1729131824.pdf)

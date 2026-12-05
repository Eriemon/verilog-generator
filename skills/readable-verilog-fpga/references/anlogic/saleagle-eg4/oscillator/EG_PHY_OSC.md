# EG_PHY_OSC

**适用目标**　anlogic/saleagle-eg4 / oscillator。

用 EG4 的物理振荡器给片内逻辑供钟。定时约束和频率容差按所选具体器件配置。

## 用途

使用 Eagle 器件片内振荡器，为独立运行的控制逻辑提供本地时钟。适合无需外部频率基准、且时序预算能容纳振荡频率偏差的场合。

## 完整示例

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: EG_PHY_OSC
// Module Name: eg_phy_osc_example
// Description: Uses EG_PHY_OSC for clock generation.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: EG_PHY_OSC.md
// Dependencies: EG_PHY_OSC
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: EG_PHY_OSC
// 模块名称: eg_phy_osc_example
// 模块说明: 使用 Eagle 器件片内振荡器，为独立运行的控制逻辑提供本地时钟。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: EG_PHY_OSC.md
// 依赖文件: EG_PHY_OSC
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module eg_phy_osc_example
(
	//----------------时钟与复位----------------//
	output wire o_clk                           // osc_clk：片内时钟输出
);

	//--------------模块实例化区域--------------//
	// EG_PHY_OSC：使用 Eagle 器件片内振荡器，为独立运行的控制逻辑提供本地时钟。
	EG_PHY_OSC #(
		.STDBY("DISABLE")                       // 参数，本例关闭待机功能。
	)u_core(
		.osc_dis(1'b0),                         // 1 位，保持振荡器工作。
		.osc_clk(o_clk)                         // 1 位，片内时钟输出。
	);
endmodule
```

## 输入与预期

保持 osc_dis 为低。稳态应持续输出时钟；开源声明可检查例化，频率和启动时间需使用 TD 模型或在板上测量。

![本例时序](eg_phy_osc-timing.svg) · [WaveDrom 源文件](eg_phy_osc-timing.json)

[Anlogic SALEAGLE EG4 系列](https://www.anlogic.com/en/product/fpga/saleagle/eg4) · [Yosys EG4 技术库声明](https://github.com/YosysHQ/yosys/blob/main/techlibs/anlogic/eagle_bb.v)

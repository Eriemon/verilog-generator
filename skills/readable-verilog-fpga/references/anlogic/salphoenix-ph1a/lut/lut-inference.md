# lut-inference · 四输入单热点译码

**适用目标**　anlogic / SALPHOENIX PH1A。按目标型号在 TD 中综合四输入译码。EG4 可核对 Yosys 的 AL_MAP_LUT4 映射；PH1A 检查自身打包结构及逻辑等效。

## 用途

用可综合的比较表达式描述固定码字译码。适合只关心命中条件、希望由目标综合工具选择 LUT 和输入排列的控制逻辑。

## 参数与连接

四位 key_bits 取自本模块接口；hit 只在十进制 11 有效。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。其中`hit` 对应 `o_lut_result`。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: lut-inference
// Module Name: lut_inference_example
// Description: Demonstrates combinational lookup.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: lut-inference.md
// Dependencies: None
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: lut-inference
// 模块名称: lut_inference_example
// 模块说明: 用可综合的比较表达式描述固定码字译码。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: lut-inference.md
// 依赖文件: 无
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module lut_inference_example
(
	//----------------查表与选择----------------//
	input wire [3:0] i_key_bits,                // 选择查找表条目的输入位
	output wire o_lut_result                    // 当前输入组合的查表结果
);

	//---------------输出信号连线---------------//
	// i_key_bits[0] 是最低权位，组合结果无读时钟、无复位。
	assign o_lut_result = (i_key_bits == 4'b1011);
endmodule
```

## 采样与边界

组合查表没有时钟或复位。输入稳定后读取输出；若接在流水边界，另外寄存结果。多位地址同时改变时不能承诺无毛刺。

## 输入与预期

![本例时序](lut-inference-timing.svg)

[WaveDrom 源文件](lut-inference-timing.json)

每格切换一次地址；信号稳定后检查组合结果，地址按十进制显示。

穷举 16 个输入，只在 1011 输出 1。以 {D,C,B,A}=key_bits 的位序表达时，等价 LUT 掩码为 16’h0800。综合允许交换物理输入，读网表时应同时还原输入排列和掩码。

[Yosys Anlogic 映射模型](https://github.com/YosysHQ/yosys/blob/main/techlibs/anlogic/cells_sim.v) · [安路 PH1A 产品](https://www.anlogic.com/product/fpga/phoenix/ph1a)

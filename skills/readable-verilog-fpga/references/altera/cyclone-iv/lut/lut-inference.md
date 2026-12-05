# lut-inference · 四输入单热点译码

**适用目标**　altera / Cyclone IV。按该系列的 LE/ALM 由 Quartus 综合逻辑；查 Technology Map Viewer 的输入重排、常量折叠和 lut_mask。Cyclone V 的 ATOM 不能直接移到其他系列。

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

[Quartus Cyclone V 器件手册](https://community.altera.com/t5/s/jgyke29768/attachments/jgyke29768/fpga-device/81205/1/cyclone5_handbook.pdf)

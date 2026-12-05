# SRL16E

**适用目标**　xilinx/spartan-7 / srl。

SliceM LUT 配成 1～16 级可选延迟。深度等于 i_tap + 1，输出组合选级，CE 只控制移位。

## 用途

用一个 LUT 保存串行采样的历史值，并按地址选取延迟抽头。适合流水线对齐或可调位延迟，以使能沿的数量计算延迟。

## 完整示例

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: SRL16E
// Module Name: srl16e_example
// Description: Uses SRL16E for variable-depth shifting.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: SRL16E.md
// Dependencies: SRL16E
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: SRL16E
// 模块名称: srl16e_example
// 模块说明: 用一个 LUT 保存串行采样的历史值，并按地址选取延迟抽头。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: SRL16E.md
// 依赖文件: SRL16E
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module srl16e_example
(
	//----------------时钟与复位----------------//
	input wire i_clk,                           // CLK：移位时钟

	//--------------移位与抽头选择--------------//
	input wire i_enable,                        // CE：高时在上升沿推进一级
	input wire i_data,                          // D：进入第一级的数据
	input wire [3:0] i_tap,                     // 选择移位寄存器读抽头
	output wire o_sample                        // Q：由地址选择的级输出
);

	//--------------模块实例化区域--------------//
	// SRL16E：用一个 LUT 保存串行采样的历史值，并按地址选取延迟抽头。
	SRL16E #(
		.INIT(16'h0000)                         // 参数，上电时 16 个存储位均为零。
	)u_core(
		.A0(i_tap[0]),                          // 1 位，抽头地址第 0 位。
		.A1(i_tap[1]),                          // 1 位，抽头地址第 1 位。
		.A2(i_tap[2]),                          // 1 位，抽头地址第 2 位。
		.A3(i_tap[3]),                          // 1 位，抽头地址第 3 位。
		.CE(i_enable),                          // 1 位，高时在上升沿推进一级。
		.CLK(i_clk),                            // 1 位，移位时钟。
		.D(i_data),                             // 1 位，进入第一级的数据。
		.Q(o_sample)                            // 1 位，由地址选择的级输出。
	);
endmodule
```

## 输入与预期

i_tap=1，连续送入 1、0，第二个有效沿后 Q 为 1；随后 CE 拉低，Q 保持。

![本例时序](srl16e-timing.svg) · [WaveDrom 源文件](srl16e-timing.json)

[AMD UG953 · SRL16E](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/SRL16E)

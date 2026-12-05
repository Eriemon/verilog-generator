# signed-mult-inference

**适用目标**　hercules/hme-h7 / dsp。

H7P20 的产品表列有嵌入式 DSP56V2 和 10 × 10 运算模式。 这是可综合的乘法推断示例。若必须占用硬块，应在对应工具的映射报告核对该实例使用的 DSP 或乘法器数量和时钟级。

## 用途

用可综合的有符号乘法表达一次带使能的定点运算。适合先确定精度和寄存延迟、再用目标工具检查乘法是否映射到硬件乘法器的场合。

## 完整示例

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: signed-mult-inference
// Module Name: signed_mult_inference_example
// Description: Demonstrates arithmetic.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: signed-mult-inference.md
// Dependencies: None
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: signed-mult-inference
// 模块名称: signed_mult_inference_example
// 模块说明: 用可综合的有符号乘法表达一次带使能的定点运算。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: signed-mult-inference.md
// 依赖文件: 无
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module signed_mult_inference_example
(
	//----------------时钟与复位----------------//
	input wire i_clk,                           // 逻辑工作时钟

	//-----------------算术运算-----------------//
	input wire i_en,                            // 允许本拍更新输出乘积
	input wire [9:0] i_a,                       // 第一个运算操作数
	input wire [9:0] i_b,                       // 第二个运算操作数
	output reg [19:0] o_product                 // 两个有符号输入的乘积
);

	//-------------主要任务处理区域-------------//
	// 使能时在上升沿保存 10 × 10 二补数乘积。
	always@(posedge i_clk)begin
		if(i_en)o_product <= $signed(i_a) * $signed(i_b);
	end
endmodule
```

## 输入与预期

先以 −3 × 7 写入 −21，再撤销使能并改变操作数，结果应保持。恢复使能后检查 −512 × −512 的完整 20 位结果 262144。

![本例时序](signed-mult-inference-timing.svg) · [WaveDrom 源文件](signed-mult-inference-timing.json)

[Hercules H7P20 产品页与 H7 DSP 手册入口](https://www.hercules-micro.com/index/index/core?id=16)

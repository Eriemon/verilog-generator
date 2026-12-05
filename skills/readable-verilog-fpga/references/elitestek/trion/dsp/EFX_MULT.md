# EFX_MULT

**适用目标**　elitestek/trion / dsp。

Trion 专用 18 × 18 有符号乘法器。较窄的有符号数需符号扩展，无符号数须为符号位留出零位。

## 用途

用 Trion 的 18 × 18 位硬乘法器计算样本与系数的乘积。适合需要 36 位全精度结果的定点运算；处理无符号量时要给符号位留出零位。

## 完整示例

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: EFX_MULT
// Module Name: efx_mult_example
// Description: Uses EFX_MULT for arithmetic.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: EFX_MULT.md
// Dependencies: EFX_MULT
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: EFX_MULT
// 模块名称: efx_mult_example
// 模块说明: 用 Trion 的 18 × 18 位硬乘法器计算样本与系数的乘积。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: EFX_MULT.md
// 依赖文件: EFX_MULT
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module efx_mult_example
(
	//-----------------算术运算-----------------//
	input wire [17:0] i_a,                      // A：二补数被乘数
	input wire [17:0] i_b,                      // B：二补数乘数
	output wire [35:0] o_product                // O：组合乘积，完整保留符号
);

	//--------------模块实例化区域--------------//
	// EFX_MULT：用 Trion 的 18 × 18 位硬乘法器计算样本与系数的乘积。
	EFX_MULT #(
		.WIDTH(18),                             // 参数，选择完整的 18 位乘法器。
		.A_REG(0),                              // 参数，旁路 A 级。
		.B_REG(0),                              // 参数，旁路 B 级。
		.O_REG(0),                              // 参数，旁路 O 级。
		.RSTA_POLARITY(1'b1),                   // 参数，复位高有效。
		.RSTB_POLARITY(1'b1),                   // 参数，复位高有效。
		.RSTO_POLARITY(1'b1)                    // 参数，复位高有效。
	)u_core(
		.A(i_a),                                // 18 位，二补数被乘数。
		.B(i_b),                                // 18 位，二补数乘数。
		.O(o_product),                          // 36 位，组合乘积，完整保留符号。
		.CLK(1'b0),                             // 1 位，旁路所有寄存器，时钟固定。
		.CEA(1'b1),                             // 1 位，A 级时钟使能置高。
		.RSTA(1'b0),                            // 1 位，A 级复位固定为无效。
		.CEB(1'b1),                             // 1 位，B 级时钟使能置高。
		.RSTB(1'b0),                            // 1 位，B 级复位固定为无效。
		.CEO(1'b1),                             // 1 位，O 级时钟使能置高。
		.RSTO(1'b0)                             // 1 位，O 级复位固定为无效。
	);
endmodule
```

## 输入与预期

输入二补数 −3 与 7，应在组合路径稳定后得到 36 位 −21；再以零和最大正数检查位宽。

![本例时序](efx_mult-timing.svg) · [WaveDrom 源文件](efx_mult-timing.json)

[Efinix Quantum Trion Primitives User Guide，EFX_MULT](https://www.efinixinc.com/docs/efinity-quantum-primitives-ug-v4.4.pdf#page=21)

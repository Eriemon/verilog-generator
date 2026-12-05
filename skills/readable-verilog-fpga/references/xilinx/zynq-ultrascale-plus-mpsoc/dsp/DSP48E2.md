# DSP48E2

**适用目标**　xilinx/zynq-ultrascale-plus-mpsoc / dsp。

单块 DSP 的 27 × 18 位有符号组合乘法。输入按二补数编码，48 位 P 保留符号扩展；没有外加时钟延迟。

## 用途

在 UltraScale 或 UltraScale+ 的 DSP 切片中计算定点乘积。适合一侧操作数需要 27 位、另一侧为 18 位的滤波或缩放运算，避免在 fabric 中拼接额外乘法逻辑。

## 完整示例

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: DSP48E2
// Module Name: dsp48e2_example
// Description: Uses DSP48E2 for arithmetic.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: DSP48E2.md
// Dependencies: DSP48E2
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: DSP48E2
// 模块名称: dsp48e2_example
// 模块说明: 在 UltraScale 或 UltraScale+ 的 DSP 切片中计算定点乘积。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: DSP48E2.md
// 依赖文件: DSP48E2
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module dsp48e2_example
(
	//-----------------算术运算-----------------//
	input wire [26:0] i_a,                      // 第一个运算操作数
	input wire [17:0] i_b,                      // B：18 位二补数操作数
	output wire [47:0] o_product                // P：完整符号扩展乘积
);

	//--------------模块实例化区域--------------//
	// DSP48E2：在 UltraScale 或 UltraScale+ 的 DSP 切片中计算定点乘积。
	DSP48E2 #(
		.USE_MULT("MULTIPLY"),                  // 参数，启用乘法通路。
		.ACASCREG(0),                           // 参数，旁路A 级联寄存级。
		.ADREG(0),                              // 参数，旁路预加器寄存级。
		.ALUMODEREG(0),                         // 参数，旁路ALU 模式寄存级。
		.AREG(0),                               // 参数，旁路A寄存级。
		.BCASCREG(0),                           // 参数，旁路B 级联寄存级。
		.BREG(0),                               // 参数，旁路B寄存级。
		.CARRYINREG(0),                         // 参数，旁路进位寄存级。
		.CARRYINSELREG(0),                      // 参数，旁路进位选择寄存级。
		.CREG(0),                               // 参数，旁路C寄存级。
		.DREG(0),                               // 参数，旁路D寄存级。
		.INMODEREG(0),                          // 参数，旁路输入选择寄存级。
		.MREG(0),                               // 参数，旁路乘积寄存级。
		.OPMODEREG(0),                          // 参数，旁路运算控制寄存级。
		.PREG(0)                                // 参数，旁路结果寄存级。
	)u_core(
		.ACOUT(),                               // 30 位，级联或状态输出，本例不使用。
		.BCOUT(),                               // 18 位，级联或状态输出，本例不使用。
		.CARRYCASCOUT(),                        // 1 位，级联或状态输出，本例不使用。
		.CARRYOUT(),                            // 4 位，级联或状态输出，本例不使用。
		.MULTSIGNOUT(),                         // 1 位，级联或状态输出，本例不使用。
		.OVERFLOW(),                            // 1 位，级联或状态输出，本例不使用。
		.P(o_product),                          // 48 位，完整符号扩展乘积。
		.PATTERNBDETECT(),                      // 1 位，级联或状态输出，本例不使用。
		.PATTERNDETECT(),                       // 1 位，级联或状态输出，本例不使用。
		.PCOUT(),                               // 48 位，级联或状态输出，本例不使用。
		.UNDERFLOW(),                           // 1 位，级联或状态输出，本例不使用。
		.XOROUT(),                              // 8 位，级联或状态输出，本例不使用。
		.A({{3{i_a[26]}}, i_a}),                // 30 位，符号扩展后的 A 操作数。
		.ACIN(30'b0),                           // 30 位，本例停用该输入通路。
		.ALUMODE(4'b0),                         // 4 位，选择加法，合成两项部分积。
		.B(i_b),                                // 18 位，18 位二补数操作数。
		.BCIN(18'b0),                           // 18 位，本例停用该输入通路。
		.C(48'b0),                              // 48 位，本例停用该输入通路。
		.CARRYCASCIN(1'b0),                     // 1 位，本例停用该输入通路。
		.CARRYIN(1'b0),                         // 1 位，本例停用该输入通路。
		.CARRYINSEL(3'b0),                      // 3 位，本例停用该输入通路。
		.CEA1(1'b0),                            // 1 位，旁路寄存级，使能固定无效。
		.CEA2(1'b0),                            // 1 位，旁路寄存级，使能固定无效。
		.CEAD(1'b0),                            // 1 位，旁路寄存级，使能固定无效。
		.CEALUMODE(1'b0),                       // 1 位，旁路寄存级，使能固定无效。
		.CEB1(1'b0),                            // 1 位，旁路寄存级，使能固定无效。
		.CEB2(1'b0),                            // 1 位，旁路寄存级，使能固定无效。
		.CEC(1'b0),                             // 1 位，旁路寄存级，使能固定无效。
		.CECARRYIN(1'b0),                       // 1 位，旁路寄存级，使能固定无效。
		.CECTRL(1'b0),                          // 1 位，旁路寄存级，使能固定无效。
		.CED(1'b0),                             // 1 位，旁路寄存级，使能固定无效。
		.CEINMODE(1'b0),                        // 1 位，旁路寄存级，使能固定无效。
		.CEM(1'b0),                             // 1 位，旁路寄存级，使能固定无效。
		.CEP(1'b0),                             // 1 位，旁路寄存级，使能固定无效。
		.CLK(1'b0),                             // 1 位，所有寄存级已旁路。
		.D(27'b0),                              // 27 位，本例停用该输入通路。
		.INMODE(5'b0),                          // 5 位，选择 A、B 直通乘法器。
		.MULTSIGNIN(1'b0),                      // 1 位，本例停用该输入通路。
		.OPMODE(9'd5),                          // 9 位，X/Y 选择乘积，其他 ALU 项为零。
		.PCIN(48'b0),                           // 48 位，本例停用该输入通路。
		.RSTA(1'b0),                            // 1 位，复位固定无效。
		.RSTALLCARRYIN(1'b0),                   // 1 位，复位固定无效。
		.RSTALUMODE(1'b0),                      // 1 位，复位固定无效。
		.RSTB(1'b0),                            // 1 位，复位固定无效。
		.RSTC(1'b0),                            // 1 位，复位固定无效。
		.RSTCTRL(1'b0),                         // 1 位，复位固定无效。
		.RSTD(1'b0),                            // 1 位，复位固定无效。
		.RSTINMODE(1'b0),                       // 1 位，复位固定无效。
		.RSTM(1'b0),                            // 1 位，复位固定无效。
		.RSTP(1'b0)                             // 1 位，复位固定无效。
	);
endmodule
```

## 输入与预期

待输入稳定后比较 $signed(o_product)。依次用 −3 × 7、0 × 7、4 × (−2) 检查符号位及零乘数。

![本例时序](dsp48e2-timing.svg) · [WaveDrom 源文件](dsp48e2-timing.json)

[AMD UG974 · DSP48E2](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries/DSP48E2)

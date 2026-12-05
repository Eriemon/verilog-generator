# DSP48E1

**适用目标**　xilinx/spartan-7 / dsp。

单块 DSP 的 25 × 18 位有符号组合乘法。输入按二补数编码，48 位 P 保留符号扩展；没有外加时钟延迟。

## 用途

用 7 Series 的一个 DSP 切片计算有符号乘积，适合定点滤波器中的样本与系数相乘。本例的 25 × 18 位操作数可以直接进入硬乘法器，乘积从 P 端取出。

## 完整示例

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: DSP48E1
// Module Name: dsp48e1_example
// Description: Uses DSP48E1 for arithmetic.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: DSP48E1.md
// Dependencies: DSP48E1
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: DSP48E1
// 模块名称: dsp48e1_example
// 模块说明: 用 7 Series 的一个 DSP 切片计算有符号乘积，适合定点滤波器中的样本与系数相乘。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: DSP48E1.md
// 依赖文件: DSP48E1
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module dsp48e1_example
(
	//-----------------算术运算-----------------//
	input wire [24:0] i_a,                      // 第一个运算操作数
	input wire [17:0] i_b,                      // B：18 位二补数操作数
	output wire [47:0] o_product                // P：完整符号扩展乘积
);

	//--------------模块实例化区域--------------//
	// DSP48E1：用 7 Series 的一个 DSP 切片计算有符号乘积，适合定点滤波器中的样本与系数相乘。
	DSP48E1 #(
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
		.A({{5{i_a[24]}}, i_a}),                // 30 位，符号扩展后的 A 操作数。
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
		.D(25'b0),                              // 25 位，本例停用该输入通路。
		.INMODE(5'b0),                          // 5 位，选择 A、B 直通乘法器。
		.MULTSIGNIN(1'b0),                      // 1 位，本例停用该输入通路。
		.OPMODE(7'd5),                          // 7 位，X/Y 选择乘积，其他 ALU 项为零。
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

![本例时序](dsp48e1-timing.svg) · [WaveDrom 源文件](dsp48e1-timing.json)

[AMD UG953 · DSP48E1](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/DSP48E1)

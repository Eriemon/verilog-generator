# GTP_APM_E2

**适用目标**　pangomicro/logos2 / dsp。

普通模式下用一个 APM 单元完成 25 × 18 位有符号乘法。X 的物理端口宽 30 位，本模式使用 X[24:0]。MODEIN[1] 必须置 1，才能将 X 送入乘法器。

## 用途

用一个 APM 运算单元完成 25 × 18 位有符号乘法。适合滤波或点积的乘积级，本例旁路预加和后加，将乘积直接交给下一级。

## 完整示例

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_APM_E2
// Module Name: gtp_apm_e2_example
// Description: Uses GTP_APM_E2 for arithmetic.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_APM_E2.md
// Dependencies: GTP_APM_E2
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_APM_E2
// 模块名称: gtp_apm_e2_example
// 模块说明: 用一个 APM 运算单元完成 25 × 18 位有符号乘法。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_APM_E2.md
// 依赖文件: GTP_APM_E2
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_apm_e2_example
(
	//-----------------算术运算-----------------//
	input wire [24:0] i_a,                      // 第一个运算操作数
	input wire [17:0] i_b,                      // Y：18 位二补数乘数
	output wire [47:0] o_product                // P：48 位符号扩展乘积
);

	//--------------模块实例化区域--------------//
	// GTP_APM_E2：用一个 APM 运算单元完成 25 × 18 位有符号乘法。
	GTP_APM_E2 #(
		.USE_MULT(1),                           // 参数，启用硬乘法器。
		.USE_PREADD(0),                         // 参数，X 直通。
		.USE_POSTADD(0),                        // 参数，P 直接取乘积。
		.USE_SIMD(0),                           // 参数，单路 25 × 18 位乘法。
		.X_REG(0),                              // 参数，旁路 X 输入寄存级。
		.Y_REG(0),                              // 参数，旁路 Y 输入寄存级。
		.MULT_REG(0)                            // 参数，旁路乘积寄存器。
	)u_core(
		.COUT(),                                // 1 位，不使用此级联输出。
		.CPO(),                                 // 48 位，不使用此级联输出。
		.CXO(),                                 // 30 位，不使用此级联输出。
		.CXBO(),                                // 25 位，不使用此级联输出。
		.P(o_product),                          // 48 位，48 位符号扩展乘积。
		.CIN(1'b0),                             // 1 位，关闭级联或未选用的运算支路。
		.CPI(48'b0),                            // 48 位，关闭级联或未选用的运算支路。
		.CXI(30'b0),                            // 30 位，关闭级联或未选用的运算支路。
		.CXBI(25'b0),                           // 25 位，关闭级联或未选用的运算支路。
		.X({{5{i_a[24]}}, i_a}),                // 30 位，低 25 位输入乘法器，高位作符号扩展。
		.XB(25'b0),                             // 25 位，关闭级联或未选用的运算支路。
		.Y(i_b),                                // 18 位，18 位二补数乘数。
		.Z(48'b0),                              // 48 位，关闭级联或未选用的运算支路。
		.MODEIN(5'b00010),                      // 5 位，选通直通 X 通路并使用当前 Y。
		.MODEY(3'b0),                           // 3 位，关闭级联或未选用的运算支路。
		.MODEZ(4'b0),                           // 4 位，关闭级联或未选用的运算支路。
		.CLK(1'b0),                             // 1 位，关闭级联或未选用的运算支路。
		.CEX1(1'b0),                            // 1 位，旁路寄存级，其使能固定无效。
		.CEX2(1'b0),                            // 1 位，旁路寄存级，其使能固定无效。
		.CEX3(1'b0),                            // 1 位，旁路寄存级，其使能固定无效。
		.CEXB(1'b0),                            // 1 位，旁路寄存级，其使能固定无效。
		.CEY1(1'b0),                            // 1 位，旁路寄存级，其使能固定无效。
		.CEY2(1'b0),                            // 1 位，旁路寄存级，其使能固定无效。
		.CEZ(1'b0),                             // 1 位，旁路寄存级，其使能固定无效。
		.CEM(1'b0),                             // 1 位，旁路寄存级，其使能固定无效。
		.CEP(1'b0),                             // 1 位，旁路寄存级，其使能固定无效。
		.CEPRE(1'b0),                           // 1 位，旁路寄存级，其使能固定无效。
		.CEMODEIN(1'b0),                        // 1 位，旁路寄存级，其使能固定无效。
		.CEMODEY(1'b0),                         // 1 位，旁路寄存级，其使能固定无效。
		.CEMODEZ(1'b0),                         // 1 位，旁路寄存级，其使能固定无效。
		.RSTX(1'b0),                            // 1 位，复位固定无效。
		.RSTXB(1'b0),                           // 1 位，复位固定无效。
		.RSTY(1'b0),                            // 1 位，复位固定无效。
		.RSTZ(1'b0),                            // 1 位，复位固定无效。
		.RSTM(1'b0),                            // 1 位，复位固定无效。
		.RSTP(1'b0),                            // 1 位，复位固定无效。
		.RSTPRE(1'b0),                          // 1 位，复位固定无效。
		.RSTMODEIN(1'b0),                       // 1 位，复位固定无效。
		.RSTMODEY(1'b0),                        // 1 位，复位固定无效。
		.RSTMODEZ(1'b0)                         // 1 位，复位固定无效。
	);
endmodule
```

## 输入与预期

比较稳定后的输出：−3 × 7 = −21、0 × 7 = 0、4 × (−2) = −8。测试负数可发现高位扩展错误。

![本例时序](gtp_apm_e2-timing.svg) · [WaveDrom 源文件](gtp_apm_e2-timing.json)

[Pango Titan2 原语指南 UG050007 入口](https://www.pangomicro.com/en/product/titan_family/194.html) · [Logos2 原语指南](https://www.pangomicro.com/en/uploads/67142089_1729131824.pdf)

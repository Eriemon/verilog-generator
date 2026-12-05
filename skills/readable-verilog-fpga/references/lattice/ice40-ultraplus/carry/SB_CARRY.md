# SB_CARRY

**适用目标**　lattice/ice40-ultraplus / carry。

iCE40 的专用进位单元。CO 是三输入多数函数；本位和可由相邻 LUT 的异或逻辑产生。

## 用途

产生一位加法的进位并接入 iCE40 专用进位链。适合拼接宽加法器；本位和由相邻逻辑另行计算。

## 完整示例

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: SB_CARRY
// Module Name: sb_carry_example
// Description: Uses SB_CARRY for carry propagation.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: SB_CARRY.md
// Dependencies: SB_CARRY
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: SB_CARRY
// 模块名称: sb_carry_example
// 模块说明: 产生一位加法的进位并接入 iCE40 专用进位链。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: SB_CARRY.md
// 依赖文件: SB_CARRY
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module sb_carry_example
(
	//-----------------进位运算-----------------//
	input wire i_a,                             // I0：本位被加数
	input wire i_b,                             // I1：本位加数
	input wire i_cin,                           // CI：前一级进位
	output wire o_cout                          // CO：三个输入中至少两个为 1 时产生进位
);

	//--------------模块实例化区域--------------//
	// SB_CARRY：产生一位加法的进位并接入 iCE40 专用进位链。
	SB_CARRY u_core(
		.I0(i_a),                               // 1 位，本位被加数。
		.I1(i_b),                               // 1 位，本位加数。
		.CI(i_cin),                             // 1 位，前一级进位。
		.CO(o_cout)                             // 1 位，三个输入中至少两个为 1 时产生进位。
	);
endmodule
```

## 输入与预期

输入 100、101、110 时 CO 应为 0、1、1。测完整进位链时在低位翻转 CI，核对高位传播。

![本例时序](sb_carry-timing.svg) · [WaveDrom 源文件](sb_carry-timing.json)

[Lattice SiliconBlue Technology Library，SB_CARRY](https://www.latticesemi.com/-/media/LatticeSemi/Documents/TechnicalBriefs/SBTICETechnologyLibrary201612.ashx?document_id=51997)

# EFX_ADD

**适用目标**　elitestek/trion / carry。

Trion 逻辑单元中的一位加法器，输出和与进位；连续位通过 CO 到下一位 CI 形成进位链。

## 用途

在 Trion 逻辑单元内计算一位全加器的和与进位。适合把多位加法沿专用进位链展开，逐位检查输入进位的传播。

## 完整示例

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: EFX_ADD
// Module Name: efx_add_example
// Description: Uses EFX_ADD for carry propagation.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: EFX_ADD.md
// Dependencies: EFX_ADD
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: EFX_ADD
// 模块名称: efx_add_example
// 模块说明: 在 Trion 逻辑单元内计算一位全加器的和与进位。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: EFX_ADD.md
// 依赖文件: EFX_ADD
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module efx_add_example
(
	//-----------------进位运算-----------------//
	input wire i_a,                             // I0：本位被加数
	input wire i_b,                             // I1：本位加数
	input wire i_cin,                           // CI：低位传入进位
	output wire o_sum,                          // O：本位和
	output wire o_cout                          // CO：送往高一位的进位
);

	//--------------模块实例化区域--------------//
	// EFX_ADD：在 Trion 逻辑单元内计算一位全加器的和与进位。
	EFX_ADD #(
		.I0_POLARITY(1'b1),                     // 参数，I0 原极性。
		.I1_POLARITY(1'b1)                      // 参数，I1 原极性。
	)u_core(
		.I0(i_a),                               // 1 位，本位被加数。
		.I1(i_b),                               // 1 位，本位加数。
		.CI(i_cin),                             // 1 位，低位传入进位。
		.O(o_sum),                              // 1 位，本位和。
		.CO(o_cout)                             // 1 位，送往高一位的进位。
	);
endmodule
```

## 输入与预期

枚举八种输入组合，比较 {o_cout,o_sum} 与两位无符号加法结果。保持 A=1，依次把 B、CI 设为 00、01、11，结果应为 01、10、11。

![本例时序](efx_add-timing.svg) · [WaveDrom 源文件](efx_add-timing.json)

[Efinix Trion Primitives User Guide，EFX_ADD](https://www.efinixinc.com/docs/efinity-quantum-primitives-ug-v4.4.pdf)

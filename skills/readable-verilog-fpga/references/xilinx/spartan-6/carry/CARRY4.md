# CARRY4 · 专用加法进位链

**适用目标**　xilinx / Spartan-6。本例一次相加两个 4 位无符号数及 cin。各位传播条件为 a XOR b。传播为 0 时两个操作数位相等，此时从 DI 取 a 即得到本位应产生的进位。

## 用途

用专用进位链实现多位加法、减法或比较中的逐位进位传播。适合算术路径需要利用相邻逻辑单元的快速级联，本例同时观察和位及各级进位。

## 参数与连接

CO 的最高位可送下一段 CI，O 为低位和。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。其中`a` 对应 `i_operand_a`、`b` 对应 `i_operand_b`。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: CARRY4
// Module Name: carry4_example
// Description: Uses CARRY4 for carry propagation.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: CARRY4.md
// Dependencies: CARRY4
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: CARRY4
// 模块名称: carry4_example
// 模块说明: 用专用进位链实现多位加法、减法或比较中的逐位进位传播。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: CARRY4.md
// 依赖文件: CARRY4
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module carry4_example
(
	//-----------------进位运算-----------------//
	input wire i_cin,                           // CI：来自前一级的进位；最低段可接常量 0
	input wire [3:0] i_operand_a,               // DI：传播无效时的进位源
	input wire [3:0] i_operand_b,               // 第二个运算操作数
	output wire [3:0] o_sum_bits,               // O：逐位和，宽度与操作数相同
	output wire [3:0] o_carry_bits              // CO：每一位的进位，最高位为该段溢出
);

	//--------------模块实例化区域--------------//
	// CO 的最高位可送下一段 CI，O 为低位和。
	CARRY4 u_core(
		.CI(i_cin),                             // 1 位，来自前一级的进位；最低段可接常量 0。
		.CYINIT(1'b0),                          // 1 位，初始进位由 CI 提供，另一路初始输入固定为零。
		.S(i_operand_a ^ i_operand_b),          // 4 位，逐位传播选择。
		.DI(i_operand_a),                       // 4 位，传播无效时的进位源。
		.O(o_sum_bits),                         // 4 位，逐位和，宽度与操作数相同。
		.CO(o_carry_bits)                       // 4 位，每一位的进位，最高位为该段溢出。
	);
endmodule
```

## 采样与边界

本单元为组合逻辑。跨段串接会增加进位路径；若插寄存器，需一起延迟未处理的高位和 valid。

## 输入与预期

![本例时序](carry4-timing.svg)

[WaveDrom 源文件](carry4-timing.json)

组合结果在输入稳定后采样；多位加法的进位输入固定为零。

令 a 全 1、b=0、cin=1，期望 sum_bits 全 0、最高 CO 为 1。再送 a=3、b=1、cin=0，应得到 4；遍历小位宽与扩展一位的 RTL 加法逐项比较。

[AMD CARRY4](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/CARRY4)

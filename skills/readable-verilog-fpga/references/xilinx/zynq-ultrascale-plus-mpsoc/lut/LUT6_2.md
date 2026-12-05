# LUT6_2 · 共享输入的双输出 LUT

**适用目标**　xilinx / Zynq UltraScale+ MPSoC。O5 总是索引 INIT 的低 32 位；O6 用 I5 选择高或低半区。要同时得到两个独立的五输入函数，可以将 I5 接 1，再分别编程两半。

## 用途

用一份 LUT 同时实现两个共享输入的组合函数。适合半加器这类要从同一组输入得到两个结果的电路，选型时需检查两个函数能否共用输入和 INIT 的低半表。

## 参数与连接

本例用一只 LUT 同时输出 a XOR b 与 a AND b。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。其中`a` 对应 `i_operand_a`、`b` 对应 `i_operand_b`。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: LUT6_2
// Module Name: lut6_2_example
// Description: Uses LUT6_2 for combinational lookup.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: LUT6_2.md
// Dependencies: LUT6_2
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: LUT6_2
// 模块名称: lut6_2_example
// 模块说明: 用一份 LUT 同时实现两个共享输入的组合函数。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: LUT6_2.md
// 依赖文件: LUT6_2
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module lut6_2_example
(
	//----------------查表与选择----------------//
	input wire i_operand_a,                     // I0：真值表地址的最低位
	input wire i_operand_b,                     // I1：真值表地址权重 2
	output wire o_sum_bit,                      // O5：低半区组合输出 a XOR b
	output wire o_carry_bit                     // O6：上半区组合输出 a AND b
);

	//--------------模块实例化区域--------------//
	// 本例用一只 LUT 同时输出 i_operand_a XOR i_operand_b 与 i_operand_a AND i_operand_b。
	LUT6_2 #(
		.INIT(64'h8888_8888_6666_6666)          // 参数，下半区为异或，上半区为与；每四位重复一组二输入真值表。
	)u_core(
		.I0(i_operand_a),                       // 1 位，真值表地址的最低位。
		.I1(i_operand_b),                       // 1 位，真值表地址权重 2。
		.I2(1'b0),                              // 1 位，本例只用两个变量；此地址位固定为零。
		.I3(1'b0),                              // 1 位，本例只用两个变量；此地址位固定为零。
		.I4(1'b0),                              // 1 位，本例只用两个变量；此地址位固定为零。
		.I5(1'b1),                              // 1 位，O6 固定选择上半区；O5 不受这一位影响。
		.O5(o_sum_bit),                         // 1 位，低半区组合输出 a XOR b。
		.O6(o_carry_bit)                        // 1 位，上半区组合输出 a AND b。
	);
endmodule
```

## 采样与边界

组合查表没有时钟或复位。输入稳定后读取输出；若接在流水边界，另外寄存结果。多位地址同时改变时不能承诺无毛刺。

## 输入与预期

![本例时序](lut6_2-timing.svg)

[WaveDrom 源文件](lut6_2-timing.json)

组合结果在输入稳定后采样；多位加法的进位输入固定为零。

输入 ab 为 00、01、10、11 时，(sum_bit,carry_bit) 依次为 00、10、10、01。若误将 I5 接 0，两路都读下半区。

[AMD 双输出 LUT 真值表关系](https://docs.amd.com/r/en-US/ug574-ultrascale-clb/LUT-Primitives)

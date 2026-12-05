# GTP_LUT8

**适用目标**　Pango Titan2 / lut。

以 8 输入全 1 译码为例。INIT 的第 k 位就是地址 k 的组合输出，I0 的权重为 1。

## 用途

用 INIT 真值表实现一个最多依赖 8 个输入的组合函数。适合固定码字译码或多个控制条件的组合判断；各输入在表中的地址权重决定哪些输入组合会命中。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_LUT8
// Module Name: gtp_lut8_example
// Description: Uses GTP_LUT8 for combinational lookup.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_LUT8.md
// Dependencies: GTP_LUT8
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_LUT8
// 模块名称: gtp_lut8_example
// 模块说明: 用 INIT 真值表实现一个最多依赖 8 个输入的组合函数。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_LUT8.md
// 依赖文件: GTP_LUT8
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_lut8_example
(
	//----------------查表与选择----------------//
	output wire o_hit,                          // Z：所有输入为 1 时输出高
	input wire [7:0] i_key                      // 真值表输入索引
);

	//--------------模块实例化区域--------------//
	// GTP_LUT8：用 INIT 真值表实现一个最多依赖 8 个输入的组合函数。
	GTP_LUT8 #(
		.INIT(256'h8000000000000000000000000000000000000000000000000000000000000000) // 参数，仅最高地址项置 1。
	)u_core(
		.Z(o_hit),                              // 1 位，所有输入为 1 时输出高。
		.I0(i_key[0]),                          // 1 位，真值表地址第 0 位。
		.I1(i_key[1]),                          // 1 位，真值表地址第 1 位。
		.I2(i_key[2]),                          // 1 位，真值表地址第 2 位。
		.I3(i_key[3]),                          // 1 位，真值表地址第 3 位。
		.I4(i_key[4]),                          // 1 位，真值表地址第 4 位。
		.I5(i_key[5]),                          // 1 位，真值表地址第 5 位。
		.I6(i_key[6]),                          // 1 位，真值表地址第 6 位。
		.I7(i_key[7])                           // 1 位，真值表地址第 7 位。
	);
endmodule
```

## 输入与预期

使输入从 0 切到最大地址，再翻转最低位；待组合路径稳定后依次读到 0、1、0。

![本例时序](gtp_lut8-timing.svg) · [时序图源文件](gtp_lut8-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_LUT8.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

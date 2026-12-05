# GTP_LUT3

**适用目标**　Pango Titan2 / lut。

以 3 输入全 1 译码为例。INIT 的第 k 位就是地址 k 的组合输出，I0 的权重为 1。

## 用途

用 INIT 真值表实现一个最多依赖 3 个输入的组合函数。适合固定码字译码或多个控制条件的组合判断；各输入在表中的地址权重决定哪些输入组合会命中。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_LUT3
// Module Name: gtp_lut3_example
// Description: Uses GTP_LUT3 for combinational lookup.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_LUT3.md
// Dependencies: GTP_LUT3
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_LUT3
// 模块名称: gtp_lut3_example
// 模块说明: 用 INIT 真值表实现一个最多依赖 3 个输入的组合函数。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_LUT3.md
// 依赖文件: GTP_LUT3
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_lut3_example
(
	//----------------查表与选择----------------//
	output wire o_hit,                          // Z：所有输入为 1 时输出高
	input wire [2:0] i_key                      // 真值表输入索引
);

	//--------------模块实例化区域--------------//
	// GTP_LUT3：用 INIT 真值表实现一个最多依赖 3 个输入的组合函数。
	GTP_LUT3 #(
		.INIT(8'h80)                            // 参数，仅最高地址项置 1。
	)u_core(
		.Z(o_hit),                              // 1 位，所有输入为 1 时输出高。
		.I0(i_key[0]),                          // 1 位，真值表地址第 0 位。
		.I1(i_key[1]),                          // 1 位，真值表地址第 1 位。
		.I2(i_key[2])                           // 1 位，真值表地址第 2 位。
	);
endmodule
```

## 输入与预期

使输入从 0 切到最大地址，再翻转最低位；待组合路径稳定后依次读到 0、1、0。

![本例时序](gtp_lut3-timing.svg) · [时序图源文件](gtp_lut3-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_LUT3.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

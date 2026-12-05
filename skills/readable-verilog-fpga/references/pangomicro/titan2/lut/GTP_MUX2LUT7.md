# GTP_MUX2LUT7

**适用目标**　Pango Titan2 / lut。

宽 LUT 的末级选择器。两个数据输入接下一级宽度的两张真值表输出，S 接逻辑地址最高位。

## 用途

合并两张 6 输入真值表的输出，由第 7 个输入选择高半表或低半表。适合实现输入数超出单张子表容量的宽组合函数。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_MUX2LUT7
// Module Name: gtp_mux2lut7_example
// Description: Uses GTP_MUX2LUT7 for combinational lookup.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_MUX2LUT7.md
// Dependencies: GTP_MUX2LUT7
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_MUX2LUT7
// 模块名称: gtp_mux2lut7_example
// 模块说明: 合并两张 6 输入真值表的输出，由第 7 个输入选择高半表或低半表。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_MUX2LUT7.md
// 依赖文件: GTP_MUX2LUT7
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_mux2lut7_example
(
	//----------------查表与选择----------------//
	output wire o_value,                        // Z：已选择的查表结果
	input wire i_low,                           // I0：低半表结果
	input wire i_high,                          // I1：高半表结果
	input wire i_sel                            // S：地址最高位，1 选择 I1
);

	//--------------模块实例化区域--------------//
	// GTP_MUX2LUT7：合并两张 6 输入真值表的输出，由第 7 个输入选择高半表或低半表。
	GTP_MUX2LUT7 u_core(
		.Z(o_value),                            // 1 位，已选择的查表结果。
		.I0(i_low),                             // 1 位，低半表结果。
		.I1(i_high),                            // 1 位，高半表结果。
		.S(i_sel)                               // 1 位，地址最高位，1 选择 I1。
	);
endmodule
```

## 输入与预期

令两路输入分别为 0 和 1，改变选择位时应依次观察到各自的稳定电平。

![本例时序](gtp_mux2lut7-timing.svg) · [时序图源文件](gtp_mux2lut7-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_MUX2LUT7.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

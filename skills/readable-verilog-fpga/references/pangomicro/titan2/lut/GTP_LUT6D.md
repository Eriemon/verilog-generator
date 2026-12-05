# GTP_LUT6D

**适用目标**　Pango Titan2 / lut。

双输出 LUT 实现半加器。Z5 始终取低 32 位表，Z 由 I5 选择高低表。

## 用途

用一份 LUT 同时实现两个共享输入的组合函数。适合半加器这类要从同一组输入得到两个结果的电路，选型时需检查两个函数能否共用输入和 INIT 的低半表。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_LUT6D
// Module Name: gtp_lut6d_example
// Description: Uses GTP_LUT6D for combinational lookup.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_LUT6D.md
// Dependencies: GTP_LUT6D
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_LUT6D
// 模块名称: gtp_lut6d_example
// 模块说明: 用一份 LUT 同时实现两个共享输入的组合函数。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_LUT6D.md
// 依赖文件: GTP_LUT6D
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_lut6d_example
(
	//----------------查表与选择----------------//
	output wire o_carry,                        // Z：输出 A AND B
	output wire o_sum,                          // Z5：输出 A XOR B
	input wire i_a,                             // I0：输入 A，真值表最低地址位
	input wire i_b                              // I1：输入 B
);

	//--------------模块实例化区域--------------//
	// GTP_LUT6D：用一份 LUT 同时实现两个共享输入的组合函数。
	GTP_LUT6D #(
		.INIT(64'h8888_8888_6666_6666)          // 参数，低半表为异或，高半表为与。
	)u_core(
		.Z(o_carry),                            // 1 位，输出 A AND B。
		.Z5(o_sum),                             // 1 位，输出 A XOR B。
		.I0(i_a),                               // 1 位，输入 A，真值表最低地址位。
		.I1(i_b),                               // 1 位，输入 B。
		.I2(1'b0),                              // 1 位，未用的地址位。
		.I3(1'b0),                              // 1 位，未用的地址位。
		.I4(1'b0),                              // 1 位，未用的地址位。
		.I5(1'b1)                               // 1 位，Z 固定选择高半表。
	);
endmodule
```

## 输入与预期

令 A、B 遍历 00、01、10、11。和应为 0、1、1、0，进位应为 0、0、0、1。

![本例时序](gtp_lut6d-timing.svg) · [时序图源文件](gtp_lut6d-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_LUT6D.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

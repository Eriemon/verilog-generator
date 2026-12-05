# GTP_LUT1

**适用目标**　Pango Titan2 / lut。

一输入 LUT 配成同相缓冲，INIT[1:0] = 10。

## 用途

用 INIT 真值表实现一个最多依赖 1 个输入的组合函数。适合对单根控制信号做同相或反相映射，检查工具如何实现信号极性。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_LUT1
// Module Name: gtp_lut1_example
// Description: Uses GTP_LUT1 for combinational lookup.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_LUT1.md
// Dependencies: GTP_LUT1
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_LUT1
// 模块名称: gtp_lut1_example
// 模块说明: 用 INIT 真值表实现一个最多依赖 1 个输入的组合函数。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_LUT1.md
// 依赖文件: GTP_LUT1
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_lut1_example
(
	//----------------查表与选择----------------//
	output wire o_hit,                          // Z：译码结果
	input wire i_key                            // I0：真值表地址
);

	//--------------模块实例化区域--------------//
	// GTP_LUT1：用 INIT 真值表实现一个最多依赖 1 个输入的组合函数。
	GTP_LUT1 #(
		.INIT(2'b10)                            // 参数，输入 1 选高位，输入 0 选低位。
	)u_core(
		.Z(o_hit),                              // 1 位，译码结果。
		.I0(i_key)                              // 1 位，真值表地址。
	);
endmodule
```

## 输入与预期

输入 0、1、0 时输出 0、1、0。

![本例时序](gtp_lut1-timing.svg) · [时序图源文件](gtp_lut1-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_LUT1.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

# AL_MAP_LUT4 · Eagle 综合映射单元的 INIT 和输入位序

**适用目标**　anlogic / SALEAGLE EG4。这是 Yosys Anlogic 技术库的映射单元，适合核对网表与公开功能模型。移交 TD 工程时使用实际导出库和 EQN，不把开源模型当作 TD 器件时序库。

## 用途

在 Eagle 综合映射网表中表示四输入组合函数。适合对照 INIT、输入排列和输出，检查一个 RTL 译码条件是否被正确映射。

## 参数与连接

本例使用最简单的 A 直通，同时让用于网表的方程与用于功能模型的 INIT 相符。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: AL_MAP_LUT4
// Module Name: al_map_lut4_example
// Description: Uses AL_MAP_LUT4 for combinational lookup.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: AL_MAP_LUT4.md
// Dependencies: AL_MAP_LUT4
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: AL_MAP_LUT4
// 模块名称: al_map_lut4_example
// 模块说明: 在 Eagle 综合映射网表中表示四输入组合函数。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: AL_MAP_LUT4.md
// 依赖文件: AL_MAP_LUT4
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module al_map_lut4_example
(
	//----------------查表与选择----------------//
	input wire i_in_bit,                        // a：最低权输入，信号沿组合路径传到 o
	output wire o_out_bit                       // o：小写 formal，为一位组合输出
);

	//--------------模块实例化区域--------------//
	// 本例使用最简单的 A 直通，同时让用于网表的方程与用于功能模型的 INIT 相符。
	AL_MAP_LUT4 #(
		.INIT(16'hAAAA),                        // 参数，奇数地址置位，实际输出仅依赖最低地址位 a。
		.EQN("(A)")                             // 参数，对应同一逻辑的映射方程。
	)u_core(
		.a(i_in_bit),                           // 1 位，最低权输入，信号沿组合路径传到 o。
		.b(1'b0),                               // 1 位，此方程不依赖第二个输入。
		.c(1'b0),                               // 1 位，此方程不依赖第三个输入。
		.d(1'b0),                               // 1 位，此方程不依赖第四个输入。
		.o(o_out_bit)                           // 1 位，小写 formal，为一位组合输出。
	);
endmodule
```

## 采样与边界

用于映射时可发生 LUT 合并或直接连线，资源计数以最终报告为准。

## 输入与预期

![本例时序](al_map_lut4-timing.svg)

[WaveDrom 源文件](al_map_lut4-timing.json)

INIT 的奇数地址置位，输出跟随输入。

令 in_bit 依次为 0、1、0，out_bit 跟随。改变未用输入也不应改变输出。若将 a 接到 d 并保持原 INIT，会把有效变量接错。

[GitHub · Yosys Anlogic cells_sim.v](https://github.com/YosysHQ/yosys/blob/main/techlibs/anlogic/cells_sim.v)

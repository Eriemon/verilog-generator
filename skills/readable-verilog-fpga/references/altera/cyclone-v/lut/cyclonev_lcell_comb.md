# cyclonev_lcell_comb · Cyclone V 普通 LUT 模式的 ATOM

**适用目标**　altera / Cyclone V。用于读写特定器件原子和核对 Quartus 网表。例子把 ALM 的普通组合输出配置为六输入地址 37 译码。

## 用途

用 Cyclone V 逻辑单元的组合通路实现查表译码。适合需要按物理输入的顺序核对 LUT 掩码，以及检查综合后组合节点输出的场合。

## 参数与连接

明确关闭扩展 LUT 和共享算术模式。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。其中`hit` 对应 `o_lut_result`。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: cyclonev_lcell_comb
// Module Name: cyclonev_lcell_comb_example
// Description: Uses cyclonev_lcell_comb for combinational lookup.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: cyclonev_lcell_comb.md
// Dependencies: cyclonev_lcell_comb
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: cyclonev_lcell_comb
// 模块名称: cyclonev_lcell_comb_example
// 模块说明: 用 Cyclone V 逻辑单元的组合通路实现查表译码。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: cyclonev_lcell_comb.md
// 依赖文件: cyclonev_lcell_comb
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module cyclonev_lcell_comb_example
(
	//----------------查表与选择----------------//
	input wire [5:0] i_key_bits,                // 选择查找表条目的输入位
	output wire o_lut_result                    // combout：普通组合结果
);

	//--------------模块实例化区域--------------//
	// 明确关闭扩展 LUT 和共享算术模式。
	cyclonev_lcell_comb #(
		.lut_mask(64'h0000_0020_0000_0000),     // 参数，只选中地址 37。
		.extended_lut("off"),                   // 参数，禁用额外输入路径。
		.shared_arith("off")                    // 参数，使用普通 LUT 通路。
	)u_core(
		.dataa(i_key_bits[0]),                  // 1 位，普通 LUT6 模式，真值表地址权重 1。
		.datab(i_key_bits[1]),                  // 1 位，普通 LUT6 模式，真值表地址权重 2。
		.datac(i_key_bits[2]),                  // 1 位，普通 LUT6 模式，真值表地址权重 4。
		.datad(i_key_bits[3]),                  // 1 位，普通 LUT6 模式，真值表地址权重 8。
		.datae(i_key_bits[4]),                  // 1 位，普通 LUT6 模式，真值表地址权重 16。
		.dataf(i_key_bits[5]),                  // 1 位，普通 LUT6 模式，真值表地址权重 32。
		.datag(1'b0),                           // 1 位，普通六输入模式不用第七个输入。
		.cin(1'b0),                             // 1 位，不使用进位输入。
		.sharein(1'b0),                         // 1 位，不接共享运算链。
		.combout(o_lut_result),                 // 1 位，普通组合结果。
		.sumout(),                              // 1 位，本例不使用加法输出。
		.cout(),                                // 1 位，本例不使用进位输出。
		.shareout()                             // 1 位，本例不开共享算术。
	);
endmodule
```

## 采样与边界

组合查表没有时钟或复位。输入稳定后读取输出；若接在流水边界，另外寄存结果。多位地址同时改变时不能承诺无毛刺。

## 输入与预期

![本例时序](cyclonev_lcell_comb-timing.svg)

[WaveDrom 源文件](cyclonev_lcell_comb-timing.json)

每格切换一次地址；信号稳定后检查组合结果，地址按十进制显示。

依次送 36、37、38，应为 0、1、0；枚举全部 64 个地址。仿真时加载 cyclonev_atoms，与真实器件的 Fitter 网表核对所选模式。

[Cyclone V ATOM 接口与组合模式参考模型](https://github.com/YosysHQ/VlogHammer/blob/main/scripts/cells_cyclone_v.v)

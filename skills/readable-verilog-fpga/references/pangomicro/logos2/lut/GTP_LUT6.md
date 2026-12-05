# GTP_LUT6 · 6 输入组合译码

**适用目标**　pangomicro / Logos2。可例化原语。本例实现 key[5:0] 等于 37 时输出 1。初始化表共有 64 位，最低序输入选择相邻两位中的一位。

## 用途

用 INIT 真值表实现一个最多依赖 6 个输入的组合函数。适合固定码字译码或多个控制条件的组合判断；各输入在表中的地址权重决定哪些输入组合会命中。

## 参数与连接

将输入依次映射到从低到高的真值表地址。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。其中`hit` 对应 `o_lut_result`。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_LUT6
// Module Name: gtp_lut6_example
// Description: Uses GTP_LUT6 for combinational lookup.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_LUT6.md
// Dependencies: GTP_LUT6
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_LUT6
// 模块名称: gtp_lut6_example
// 模块说明: 用 INIT 真值表实现一个最多依赖 6 个输入的组合函数。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_LUT6.md
// 依赖文件: GTP_LUT6
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_lut6_example
(
	//----------------查表与选择----------------//
	input wire [5:0] i_key_bits,                // 选择查找表条目的输入位
	output wire o_lut_result                    // Z：单比特组合译码结果
);

	//--------------模块实例化区域--------------//
	// 将输入依次映射到从低到高的真值表地址。
	GTP_LUT6 #(
		.INIT(64'h0000_0020_0000_0000)          // 参数，只置真值表第 37 位，其他地址返回 0。
	)u_core(
		.I0(i_key_bits[0]),                     // 1 位，地址权重 1，连接用户输入第 0 位。
		.I1(i_key_bits[1]),                     // 1 位，地址权重 2，连接用户输入第 1 位。
		.I2(i_key_bits[2]),                     // 1 位，地址权重 4，连接用户输入第 2 位。
		.I3(i_key_bits[3]),                     // 1 位，地址权重 8，连接用户输入第 3 位。
		.I4(i_key_bits[4]),                     // 1 位，地址权重 16，连接用户输入第 4 位。
		.I5(i_key_bits[5]),                     // 1 位，地址权重 32，连接用户输入第 5 位。
		.Z(o_lut_result)                        // 1 位，单比特组合译码结果。
	);
endmodule
```

## 采样与边界

组合查表没有时钟或复位。输入稳定后读取输出；若接在流水边界，另外寄存结果。多位地址同时改变时不能承诺无毛刺。

## 输入与预期

![本例时序](gtp_lut6-timing.svg)

[WaveDrom 源文件](gtp_lut6-timing.json)

每格切换一次地址；信号稳定后检查组合结果，地址按十进制显示。

依次输入 36、37（二进制 100101）、38，hit 应为 0、1、0。遍历 0 到 63，逐项与 (key_bits == 37) 比较；用邻址和单热点可检出位序错误。

[Logos GTP 库](https://pangomicro.com/en/uploads/41390768_1711095922.pdf) · [Logos2 GTP 真值表](https://www.pangomicro.com/en/uploads/67142089_1729131824.pdf#page=74)；逐族核对 PDS 2022.2-SP6.10 的 common/lib/gtp_lib.v。

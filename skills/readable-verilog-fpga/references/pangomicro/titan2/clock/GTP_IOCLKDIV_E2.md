# GTP_IOCLKDIV_E2

**适用目标**　Pango Titan2 / clock。

专用于 I/O 路径的整数分频器。

## 用途

从 I/O 高速时钟产生同源的低速字时钟。适合串并接口每收发固定数量的位后，由并行逻辑处理一个完整字。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_IOCLKDIV_E2
// Module Name: gtp_ioclkdiv_e2_example
// Description: Uses GTP_IOCLKDIV_E2 for clock management.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_IOCLKDIV_E2.md
// Dependencies: GTP_IOCLKDIV_E2
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_IOCLKDIV_E2
// 模块名称: gtp_ioclkdiv_e2_example
// 模块说明: 从 I/O 高速时钟产生同源的低速字时钟。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_IOCLKDIV_E2.md
// 依赖文件: GTP_IOCLKDIV_E2
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_ioclkdiv_e2_example
(
	//----------------时钟与复位----------------//
	output wire o_clk_div,                      // CLKDIVOUT：供 I/O 字时钟域使用
	input wire i_clk,                           // CLKIN：来自可达时钟源
	input wire i_reset_n                        // RST_N：低有效分频复位
);

	//--------------模块实例化区域--------------//
	// GTP_IOCLKDIV_E2：从 I/O 高速时钟产生同源的低速字时钟。
	GTP_IOCLKDIV_E2 #(
		.DIV_FACTOR("2")                        // 参数，每两个输入周期输出一个周期。
	)u_core(
		.CLKDIVOUT(o_clk_div),                  // 1 位，供 I/O 字时钟域使用。
		.CLKIN(i_clk),                          // 1 位，来自可达时钟源。
		.RST_N(i_reset_n),                      // 1 位，低有效分频复位。
		.CE(1'b1)                               // 1 位，持续分频。
	);
endmodule
```

## 输入与预期

复位释放并进入稳态后，相邻两个输出上升沿之间应有两个输入周期。图示稳态频率比。

![本例时序](gtp_ioclkdiv_e2-timing.svg) · [时序图源文件](gtp_ioclkdiv_e2-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_IOCLKDIV_E2.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

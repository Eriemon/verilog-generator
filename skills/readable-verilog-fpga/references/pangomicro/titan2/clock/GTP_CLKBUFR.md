# GTP_CLKBUFR

**适用目标**　Pango Titan2 / clock。

将时钟送入区域网络，负载须在该网络的可达区域。

## 用途

通过区域时钟网络驱动同一区域内的时序负载。适合局部接口及其相邻逻辑共用一个时钟时，按该网络的物理覆盖范围安排布局。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_CLKBUFR
// Module Name: gtp_clkbufr_example
// Description: Uses GTP_CLKBUFR for clock management.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_CLKBUFR.md
// Dependencies: GTP_CLKBUFR
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_CLKBUFR
// 模块名称: gtp_clkbufr_example
// 模块说明: 通过区域时钟网络驱动同一区域内的时序负载。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_CLKBUFR.md
// 依赖文件: GTP_CLKBUFR
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_clkbufr_example
(
	//----------------时钟与复位----------------//
	output wire o_clk,                          // CLKOUT：送到相应时钟网络
	input wire i_clk                            // CLKIN：来自可达时钟源
);

	//--------------模块实例化区域--------------//
	// GTP_CLKBUFR：通过区域时钟网络驱动同一区域内的时序负载。
	GTP_CLKBUFR u_core(
		.CLKOUT(o_clk),                         // 1 位，送到相应时钟网络。
		.CLKIN(i_clk)                           // 1 位，来自可达时钟源。
	);
endmodule
```

## 输入与预期

保持源时钟运行，检查稳态周期和边沿数相同。

![本例时序](gtp_clkbufr-timing.svg) · [时序图源文件](gtp_clkbufr-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_CLKBUFR.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

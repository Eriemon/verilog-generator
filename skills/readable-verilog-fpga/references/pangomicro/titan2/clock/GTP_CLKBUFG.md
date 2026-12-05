# GTP_CLKBUFG

**适用目标**　Pango Titan2 / clock。

将时钟送入全局网络。

## 用途

将一个时钟源送上全局时钟网络，供多个区域的时序逻辑共同采样。适合高扇出时钟，需在布局报告中核对时钟源到全局缓冲的可达性。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_CLKBUFG
// Module Name: gtp_clkbufg_example
// Description: Uses GTP_CLKBUFG for clock management.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_CLKBUFG.md
// Dependencies: GTP_CLKBUFG
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_CLKBUFG
// 模块名称: gtp_clkbufg_example
// 模块说明: 将一个时钟源送上全局时钟网络，供多个区域的时序逻辑共同采样。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_CLKBUFG.md
// 依赖文件: GTP_CLKBUFG
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_clkbufg_example
(
	//----------------时钟与复位----------------//
	output wire o_clk,                          // CLKOUT：送到相应时钟网络
	input wire i_clk                            // CLKIN：来自可达时钟源
);

	//--------------模块实例化区域--------------//
	// GTP_CLKBUFG：将一个时钟源送上全局时钟网络，供多个区域的时序逻辑共同采样。
	GTP_CLKBUFG u_core(
		.CLKOUT(o_clk),                         // 1 位，送到相应时钟网络。
		.CLKIN(i_clk)                           // 1 位，来自可达时钟源。
	);
endmodule
```

## 输入与预期

保持源时钟运行，检查稳态周期和边沿数相同。

![本例时序](gtp_clkbufg-timing.svg) · [时序图源文件](gtp_clkbufg-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_CLKBUFG.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

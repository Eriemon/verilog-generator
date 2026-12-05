# GTP_UDID

**适用目标**　pangomicro/logos2 / deviceid。

先 LOAD 一拍，再撤销 LOAD 并连续使 SE 有效 64 拍。模型在 LOAD 沿将 DO 置 1，采集数据时须从第一个移位沿开始。

## 用途

从器件硬件读取唯一标识，并通过串行移位口交给逻辑。适合板卡追踪或生产测试中需要识别同一设计下的不同 FPGA 个体。

## 完整示例

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_UDID
// Module Name: gtp_udid_example
// Description: Uses GTP_UDID for device identification.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_UDID.md
// Dependencies: GTP_UDID
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_UDID
// 模块名称: gtp_udid_example
// 模块说明: 从器件硬件读取唯一标识，并通过串行移位口交给逻辑。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_UDID.md
// 依赖文件: GTP_UDID
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_udid_example
(
	//----------------时钟与复位----------------//
	input wire i_clk,                           // CLK：在上升沿执行加载或移位

	//---------------器件标识读出---------------//
	input wire i_load,                          // LOAD：优先加载器件标识
	input wire i_shift,                         // SE：加载撤销后逐位移出
	output wire o_bit                           // DO：在移位沿后读取，从标识最高位开始
);

	//--------------模块实例化区域--------------//
	// GTP_UDID：从器件硬件读取唯一标识，并通过串行移位口交给逻辑。
	GTP_UDID #(
		.UDID_WIDTH(64),                        // 参数，本例串行读 64 位。
		.UDID_CODE(96'h00000000_5A000000_00000000) // 参数，PDS 功能模型使用的示例值；实际 ID 随芯片变化。
	)u_core(
		.CLK(i_clk),                            // 1 位，在上升沿执行加载或移位。
		.DI(1'b0),                              // 1 位，从串行寄存器低位补零。
		.LOAD(i_load),                          // 1 位，优先加载器件标识。
		.SE(i_shift),                           // 1 位，加载撤销后逐位移出。
		.DO(o_bit)                              // 1 位，在移位沿后读取，从标识最高位开始。
	);
endmodule
```

## 输入与预期

用示例模型读出最高四位应为 0101。SE=0 且 LOAD=0 时 DO 保持。上板验证应与本颗芯片标识比较。

![本例时序](gtp_udid-timing.svg) · [WaveDrom 源文件](gtp_udid-timing.json)

[Pango Titan2 原语指南 UG050007 入口](https://www.pangomicro.com/en/product/titan_family/194.html) · [Logos2 原语指南](https://www.pangomicro.com/en/uploads/67142089_1729131824.pdf)

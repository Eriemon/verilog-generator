# USRMCLK

**适用目标**　lattice/ecp5um5g / configuration。

配置结束后由用户逻辑驱动专用 Master SPI 时钟管脚。芯片的 MCLK 是隐式连接，RTL 中仅连接这两个 fabric 侧输入。

## 用途

在 ECP5 完成配置后，从用户逻辑驱动或释放专用 MCLK 管脚。适合应用需要重新访问配置用 SPI Flash，并由 FPGA 接管 Flash 时钟的设计。

## 完整示例

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: USRMCLK
// Module Name: usrmclk_example
// Description: Uses USRMCLK for device configuration access.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: USRMCLK.md
// Dependencies: USRMCLK
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: USRMCLK
// 模块名称: usrmclk_example
// 模块说明: 在 ECP5 完成配置后，从用户逻辑驱动或释放专用 MCLK 管脚。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: USRMCLK.md
// 依赖文件: USRMCLK
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module usrmclk_example
(
	//----------------时钟与复位----------------//
	input wire i_spi_clk,                       // USRMCLKI：应用侧送往专用 MCLK 管脚的电平

	//-----------------配置访问-----------------//
	input wire i_release                        // USRMCLKTS：高时释放 MCLK 输出
);

	//--------------模块实例化区域--------------//
	// USRMCLK：在 ECP5 完成配置后，从用户逻辑驱动或释放专用 MCLK 管脚。
	USRMCLK u_core(
		.USRMCLKI(i_spi_clk),                   // 1 位，应用侧送往专用 MCLK 管脚的电平。
		.USRMCLKTS(i_release)                   // 1 位，高时释放 MCLK 输出。
	);
endmodule
```

## 输入与预期

先释放管脚。确认配置流程交还总线后，使能输出并发送完整时钟周期，再在总线空闲时释放。示意图假设外部无其他驱动。

![本例时序](usrmclk-timing.svg) · [WaveDrom 源文件](usrmclk-timing.json)

[Lattice ECP5/ECP5-5G sysCONFIG User Guide，USRMCLK](https://www.latticesemi.com/api/document/download?id=50462#page=28)

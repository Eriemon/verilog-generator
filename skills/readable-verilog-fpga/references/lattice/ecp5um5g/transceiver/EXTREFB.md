# EXTREFB

**适用目标**　lattice/ecp5um5g / transceiver。

ECP5UM/UM5G 的 DCU 专用参考时钟输入。此配置假设交流耦合，板上不再并联第二个 100 Ω 终端。选用 DC 耦合或外部偏置时重新确定参数。

## 用途

将板上的差分参考时钟从专用管脚送到高速收发器的时钟资源。适合为收发器 PLL 提供参考源，选择时需核对目标通道与参考钟管脚的物理连接。

## 完整示例

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: EXTREFB
// Module Name: extrefb_example
// Description: Uses EXTREFB for transceiver clock or status handling.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: EXTREFB.md
// Dependencies: EXTREFB
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: EXTREFB
// 模块名称: extrefb_example
// 模块说明: 将板上的差分参考时钟从专用管脚送到高速收发器的时钟资源。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: EXTREFB.md
// 依赖文件: EXTREFB
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module extrefb_example
(
	//----------------收发器接口----------------//
	input wire i_ref_p,                         // REFCLKP：专用参考钟对的正端
	input wire i_ref_n,                         // REFCLKN：专用参考钟对的负端
	output wire o_dcu_ref                       // REFCLKO：送到同一或允许共用参考钟的 DCU
);

	//--------------模块实例化区域--------------//
	// EXTREFB：将板上的差分参考时钟从专用管脚送到高速收发器的时钟资源。
	EXTREFB #(
		.REFCK_PWDNB("0b1"),                    // 参数，打开参考时钟缓冲。
		.REFCK_RTERM("0b1"),                    // 参数，选择 100 Ω 片内差分终端。
		.REFCK_DCBIAS_EN("0b1")                 // 参数，打开片内直流偏置，用于本例交流耦合输入。
	)u_core(
		.REFCLKP(i_ref_p),                      // 1 位，专用参考钟对的正端。
		.REFCLKN(i_ref_n),                      // 1 位，专用参考钟对的负端。
		.REFCLKO(o_dcu_ref)                     // 1 位，送到同一或允许共用参考钟的 DCU。
	);
endmodule
```

## 输入与预期

输入一对互补参考时钟；图示稳态时钟关系。通过 Diamond 布局报告确认所选 DCU 的参考钟可达，再按配置检查 PLL 锁定。

![本例时序](extrefb-timing.svg) · [WaveDrom 源文件](extrefb-timing.json)

[Lattice ECP5/ECP5-5G SerDes/PCS User Guide，EXTREF](https://www.latticesemi.com/api/document/download?id=50463#page=85)

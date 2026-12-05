# IDDRX1F · ECP5 1:2 双沿输入

**适用目标**　lattice / ddio。与 ODDRX1F 组成一对源同步 DDR 端点。每周期在 SCLK 两种边沿采样串行输入，提供单速并行数据。

## 用途

在输入时钟的上升沿和下降沿各捕获一位，把两个位槽交给内部并行逻辑。适合源同步 DDR 接口的输入采样。

## 参数与连接

将两条物理采样线分别交给包装层。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: IDDRX1F
// Module Name: iddrx1f_example
// Description: Uses IDDRX1F for double-data-rate I/O.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: IDDRX1F.md
// Dependencies: IDDRX1F
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: IDDRX1F
// 模块名称: iddrx1f_example
// 模块说明: 在输入时钟的上升沿和下降沿各捕获一位，把两个位槽交给内部并行逻辑。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: IDDRX1F.md
// 依赖文件: IDDRX1F
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module iddrx1f_example
(
	//---------------双沿数据接口---------------//
	input wire i_serial_in,                     // D：1 位输入，来自 sysIO 输入缓冲

	//----------------时钟与复位----------------//
	input wire i_sample_clk,                    // SCLK：提供两种采样边沿的时钟
	input wire i_reset,                         // RST：复位 DDR 输入单元

	//---------------双沿数据接口---------------//
	output wire o_rise_sample,                  // Q0：对应上升沿采样的并行输出
	output wire o_fall_sample                   // Q1：对应下降沿采样的并行输出
);

	//--------------模块实例化区域--------------//
	// 将两条物理采样线分别交给包装层。
	IDDRX1F u_core(
		.D(i_serial_in),                        // 1 位，1 位输入，来自 sysIO 输入缓冲。
		.SCLK(i_sample_clk),                    // 1 位，提供两种采样边沿的时钟。
		.RST(i_reset),                          // 1 位，复位 DDR 输入单元。
		.Q0(o_rise_sample),                     // 1 位，对应上升沿采样的并行输出。
		.Q1(o_fall_sample)                      // 1 位，对应下降沿采样的并行输出。
	);
endmodule
```

## 采样与边界

按选用器件时序图对齐 Q0/Q1 与业务字。发送与接收边沿应位于有效数据窗口；仿真将输入变化与采样沿错开。

## 输入与预期

![本例时序](iddrx1f-timing.svg)

[WaveDrom 源文件](iddrx1f-timing.json)

同一采样钟连续两个周期接收 (1,0) 和 (0,1)，读并行输出时需计入器件的对齐延迟。

在上升沿前送 1、下降沿前送 0，稳定时对应采样对为 (1,0)；再送 (0,1)。若结果恒为 (0,0) 或两个字交错，检查管脚位置、复位与采样相位再调整位序。

[ECP5 高速 I/O §8.8](https://www.latticesemi.com/api/document/download?id=50467#page=68)

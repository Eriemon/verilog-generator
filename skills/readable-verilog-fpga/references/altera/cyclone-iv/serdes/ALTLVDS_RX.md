# ALTLVDS_RX · 单 lane LVDS 接收接口

**适用目标**　altera / Cyclone IV。以 Quartus 生成的单 lane、因子 8 的 LVDS 核为例。外部 PLL、数据对齐等选项会改变生成端口，例子只展示启用对应功能时的接口。

## 用途

从 LVDS 串行输入恢复并行数据字，交给较低速的字时钟域处理。适合在 Quartus 中为接收 lane 配置固定解串比，并按训练字调整边界的设计。

## 参数与连接

将 Quartus 接收 IP 命名为 lvds_rx_1x8，选 1 lane、1:8、内部 PLL，启用通道对齐输入与字时钟输出。将生成 IP 与本模块一同编译。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: ALTLVDS_RX
// Module Name: altlvds_rx_example
// Description: Uses lvds_rx_1x8 for serial/parallel conversion.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: ALTLVDS_RX.md
// Dependencies: lvds_rx_1x8
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: ALTLVDS_RX
// 模块名称: altlvds_rx_example
// 模块说明: 从 LVDS 串行输入恢复并行数据字，交给较低速的字时钟域处理。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: ALTLVDS_RX.md
// 依赖文件: lvds_rx_1x8
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module altlvds_rx_example
(
	//-----------------串并转换-----------------//
	input wire i_serial_in,                     // rx_in：一条 LVDS lane 的接收输入

	//----------------时钟与复位----------------//
	input wire i_refclk,                        // rx_inclock：本例使用内置 PLL 的输入参考钟

	//-----------------串并转换-----------------//
	input wire i_align_req,                     // rx_channel_data_align：仅在启用数据对齐端口的配置使用
	output wire [7:0] o_rx_word,                // rx_out：宽度等于通道数乘以解串因子

	//----------------时钟与复位----------------//
	output wire o_word_clk                      // rx_outclock：并行字域时钟
);

	//--------------模块实例化区域--------------//
	// lvds_rx_1x8：从 LVDS 串行输入恢复并行数据字，交给较低速的字时钟域处理。
	lvds_rx_1x8 u_rx(
		.rx_in(i_serial_in),                    // 1 位，一条 LVDS lane 的接收输入。
		.rx_inclock(i_refclk),                  // 1 位，本例使用内置 PLL 的输入参考钟。
		.rx_out(o_rx_word),                     // 8 位，宽度等于通道数乘以解串因子。
		.rx_outclock(o_word_clk),               // 1 位，并行字域时钟。
		.rx_channel_data_align(i_align_req)     // 1 位，仅在启用数据对齐端口的配置使用。
	);
endmodule
```

## 采样与边界

读并行字使用 rx_outclock 域；发数据对齐请求后等待手册给定的恢复字钟数再检查字，不能同拍比较。

## 输入与预期

![本例时序](altlvds_rx-timing.svg)

[WaveDrom 源文件](altlvds_rx-timing.json)

字界已对齐。先传全零字，再传全一字，每格是一个串行位槽；字装载至线路的流水延迟未画入。

在已知帧界交替发送 8’h53、8’hA6，期望接收配置解释后的字连续交替。若固定旋转一位，检查 bitslip 和帧界；每字前后半段都错误时检查 PLL 相位、对齐极性和 lane 位序。

[Altera ALTLVDS_RX 接口](https://docs.altera.com/r/docs/683062/17.1/lvds-serdes-transmitter/receiver-ip-cores-user-guide/altlvds_rx-ports) · [ALTLVDS 配置参数](https://docs.altera.com/r/docs/683062/17.1/lvds-serdes-transmitter/receiver-ip-cores-user-guide/command-line-interface-parameters)

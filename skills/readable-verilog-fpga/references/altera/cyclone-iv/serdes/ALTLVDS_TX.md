# ALTLVDS_TX · 单 lane LVDS 发送接口

**适用目标**　altera / Cyclone IV。以 Quartus 生成的单 lane、因子 8 的 LVDS 核为例。外部 PLL、数据对齐等选项会改变生成端口，例子只展示启用对应功能时的接口。

## 用途

将并行发送字按配置的串化比送上 LVDS lane。适合业务逻辑按字提供数据、而外部接收器按更高速率逐位采样的接口。

## 参数与连接

将 Quartus 发送 IP 命名为 lvds_tx_1x8，选 1 lane、8:1、内部 PLL，按板级参考时钟设置输入频率。将生成 IP 与本模块一同编译。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: ALTLVDS_TX
// Module Name: altlvds_tx_example
// Description: Uses lvds_tx_1x8 for serial/parallel conversion.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: ALTLVDS_TX.md
// Dependencies: lvds_tx_1x8
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: ALTLVDS_TX
// 模块名称: altlvds_tx_example
// 模块说明: 将并行发送字按配置的串化比送上 LVDS lane。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: ALTLVDS_TX.md
// 依赖文件: lvds_tx_1x8
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module altlvds_tx_example
(
	//-----------------串并转换-----------------//
	input wire [7:0] i_tx_word,                 // tx_in：并行发送字，8 位 × 1 lane

	//----------------时钟与复位----------------//
	input wire i_refclk,                        // tx_inclock：IP 内置 PLL 的输入参考时钟

	//-----------------串并转换-----------------//
	output wire o_serial_out                    // tx_out：向物理 lane 发送串行数据
);

	//--------------模块实例化区域--------------//
	// lvds_tx_1x8：将并行发送字按配置的串化比送上 LVDS lane。
	lvds_tx_1x8 u_tx(
		.tx_in(i_tx_word),                      // 8 位，并行发送字，8 位 × 1 lane。
		.tx_inclock(i_refclk),                  // 1 位，IP 内置 PLL 的输入参考时钟。
		.tx_out(o_serial_out)                   // 1 位，向物理 lane 发送串行数据。
	);
endmodule
```

## 采样与边界

按生成核配置提供稳定参考时钟，在发送侧并行字钟对应的采样窗口前备好 tx_word；用户域和线侧时钟不是同频。

## 输入与预期

![本例时序](altlvds_tx-timing.svg)

[WaveDrom 源文件](altlvds_tx-timing.json)

字界已对齐。先传全零字，再传全一字，每格是一个串行位槽；字装载至线路的流水延迟未画入。

在已知帧界交替发送 8’h53、8’hA6，期望接收配置解释后的字连续交替。若固定旋转一位，检查 bitslip 和帧界；每字前后半段都错误时检查 PLL 相位、对齐极性和 lane 位序。

[Altera ALTLVDS_RX 接口](https://docs.altera.com/r/docs/683062/17.1/lvds-serdes-transmitter/receiver-ip-cores-user-guide/altlvds_rx-ports) · [ALTLVDS 配置参数](https://docs.altera.com/r/docs/683062/17.1/lvds-serdes-transmitter/receiver-ip-cores-user-guide/command-line-interface-parameters)

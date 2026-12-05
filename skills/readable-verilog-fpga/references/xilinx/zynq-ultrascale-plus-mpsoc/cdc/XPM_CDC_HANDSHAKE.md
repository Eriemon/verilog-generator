# XPM_CDC_HANDSHAKE · 多位控制字的一次性交付

**适用目标**　xilinx / Zynq UltraScale+ MPSoC。源域要原子交付 8 位配置字，目的域可能暂时无法接收。这里选外部握手，目的端只在有接收槽时确认。

## 用途

用请求和确认把一个多位字完整交给另一时钟域。适合低速配置更新，发送方可保持数据到握手完成，接收方一次接收同一版本的所有位。

## 参数与连接

例化 8 位总线与双向同步链。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: XPM_CDC_HANDSHAKE
// Module Name: xpm_cdc_handshake_example
// Description: Uses xpm_cdc_handshake for clock-domain crossing.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: XPM_CDC_HANDSHAKE.md
// Dependencies: xpm_cdc_handshake
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: XPM_CDC_HANDSHAKE
// 模块名称: xpm_cdc_handshake_example
// 模块说明: 用请求和确认把一个多位字完整交给另一时钟域。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: XPM_CDC_HANDSHAKE.md
// 依赖文件: xpm_cdc_handshake
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module xpm_cdc_handshake_example
(
	//-----------------源时钟域-----------------//
	input wire i_src_clk,                       // src_clk：源端控制时钟

	//-----------------跨域传输-----------------//
	input wire [7:0] i_held_word,               // src_in：源寄存器保持整个在途字
	input wire i_send_level,                    // src_send：源请求保持到 src_rcv 返回

	//----------------目的时钟域----------------//
	input wire i_dst_clk,                       // dest_clk：目的域时钟

	//-----------------跨域传输-----------------//
	input wire i_ack,                           // dest_ack：目的域接受后置高，req 撤销后清零
	output wire o_received,                     // src_rcv：源域确认，驱动四相握手回零

	//----------------目的时钟域----------------//
	output wire [7:0] o_dst_word,               // dest_out：目的域数据，仅在有效请求期间消费

	//-----------------跨域传输-----------------//
	output wire o_req                           // dest_req：目的域请求电平，每次请求只消费一次
);

	//--------------模块实例化区域--------------//
	// 例化 8 位总线与双向同步链。
	xpm_cdc_handshake #(
		.WIDTH(8),                              // 参数，一次握手交付整个 8 位字。
		.DEST_EXT_HSK(1),                       // 参数，由目的逻辑显式提供 dest_ack。
		.DEST_SYNC_FF(3),                       // 参数，向目的域传请求的同步级数。
		.SRC_SYNC_FF(3),                        // 参数，向源域传接收确认的同步级数。
		.SIM_ASSERT_CHK(1)                      // 参数，启用宏的协议检查。
	)u_core(
		.src_clk(i_src_clk),                    // 1 位，源端控制时钟。
		.src_in(i_held_word),                   // 8 位，源寄存器保持整个在途字。
		.src_send(i_send_level),                // 1 位，源请求保持到 src_rcv 返回。
		.src_rcv(o_received),                   // 1 位，源域确认，驱动四相握手回零。
		.dest_clk(i_dst_clk),                   // 1 位，目的域时钟。
		.dest_out(o_dst_word),                  // 8 位，目的域数据，仅在有效请求期间消费。
		.dest_req(o_req),                       // 1 位，目的域请求电平，每次请求只消费一次。
		.dest_ack(i_ack)                        // 1 位，目的域接受后置高，req 撤销后清零。
	);
endmodule
```

## 采样与边界

src_send 拉高前备好数据；收到 src_rcv 后撤销 src_send；待 src_rcv 清零才开始下一笔。目的端将 req 当作一次请求，不能在 req 为高的每一拍反复写寄存器。

## 输入与预期

![本例时序](xpm_cdc_handshake-timing.svg)

[WaveDrom 源文件](xpm_cdc_handshake-timing.json)

事件列跨越两个时钟域；数据从发请求至源收到确认保持稳定。

发送 A5 后使目的端停顿，再脉动接收条件。目的端只记录一次 A5，握手回零后再发 3C，共记录两字。单边时钟暂停时不应以固定目的拍数判超时。

[AMD 7 系列 XPM 库](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/Xilinx-Parameterized-Macros) · [AMD Versal AI Core XPM 库](https://docs.amd.com/r/en-US/ug1353-versal-architecture-ai-libraries/Xilinx-Parameterized-Macros) · [宏参数与端口](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries/XPM_CDC_HANDSHAKE)

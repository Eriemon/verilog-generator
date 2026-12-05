# 串并转换与硬收发器：按哪一个时钟收第一字

**适用目标**　altera / Cyclone V / serdes。E 没有硬收发器；GX/GT 等先按具体型号查 transceiver，再生成 Native PHY。普通 LVDS 串并转换单独选择。 下例为接口设计或推断接法，是否能映射取决于该料号和配置。

源同步接口有发送端转发的时钟；高速收发器的 RX 通常由 CDR 恢复时钟。先选数据路径，再定义每个字的位序、对齐边界和训练结束条件。下列是包装信号，具体 formal 以该系列模型为准。

## 用途

在接收字时钟域判定哪些字可以计入有效载荷。适合调试训练或重启后的首字问题：本页用接口就绪、字锁定和有效标志控制计数，具体收发通道由系列对应的 I/O 资源实现。

## 端口与参数

| 信号 | 源同步 I/O | 高速收发器 |
|---|---|---|
| 串行管脚 | 单端或支持该标准的差分对 | 专用 TXP/N、RXP/N 与参考时钟 |
| 并行数据 | N 位/字；双沿模式 f_bitclk=N×f_word/2 | 用户宽度、编码比和 gearbox 决定 usrclk，不能只用线速除以 payload 宽度 |
| 时钟 | 同源 fast_clk、word_clk | refclk、TX/RX 用户时钟、独立复位管理钟 |
| 对齐 | 训练字、bitslip 或固定时序 | PLL/CDR 就绪、通道复位完成、PCS 字/块锁定分别观察 |

## 接线与时序

4:1 双沿例发送并行 0xD（约定 LSB first），四个串行采样点为 1、0、1、1。接收时可以 4 种相位拼出不同字；用已知训练序列定位首位，随后再启用数据 valid。对于 8b/10b 配置应同时检查控制字符和 disparity/编码错误。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: serdes
// Module Name: serdes_example
// Description: Demonstrates serial/parallel conversion.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: serdes.md
// Dependencies: None
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: serdes
// 模块名称: serdes_example
// 模块说明: 在接收字时钟域判定哪些字可以计入有效载荷。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: serdes.md
// 依赖文件: 无
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module serdes_example
(
	//----------------时钟与复位----------------//
	input wire i_rx_word_clk,                   // 接收字接口时钟
	input wire i_rx_reset_done,                 // 接收侧完成复位序列

	//-----------------串并转换-----------------//
	input wire i_word_locked,                   // 接收字边界锁定
	input wire i_payload_valid,                 // 当前接收载荷有效
	output reg [31:0] o_words_seen              // 已接受的有效字计数
);

	//-------------主要任务处理区域-------------//
	// 只对已经完成训练的有效用户字计数。
	always@(posedge i_rx_word_clk)begin
		if(!i_rx_reset_done || !i_word_locked)o_words_seen <= 0;
		else if(i_payload_valid)o_words_seen <= o_words_seen + 1'b1;
	end
endmodule
```

## 输入与预期

![本例时序](serdes-timing.svg)

[WaveDrom 源文件](serdes-timing.json)

本地复位已释放。失去字对齐时清计数，对齐后只在有效沿累加。

重复训练字后发送两个不同字；接收端应按顺序递交一次。主动制造一位错相，验证重对齐期间 valid 屏蔽。移除参考时钟再恢复时，应走用户手册的重训/复位序列。功能模型不能给出真实 CDR 抖动容限或眼图余量。

[AMD GT Wizard 端口](https://docs.amd.com/r/en-US/gtwizard/Port-Descriptions) · [Trion 源同步 I/O](https://www.efinixinc.com/docs/trion-interfaces-ug-v8.5.pdf)

### 本系列依据

- [Cyclone V 嵌入存储](https://docs.altera.com/r/docs/683375/current/cyclone-v-device-handbook-volume-1-device-interfaces-and-integration/embedded-memory-features)
- [Cyclone V 器件手册](https://community.altera.com/t5/s/jgyke29768/attachments/jgyke29768/fpga-device/81205/1/cyclone5_handbook.pdf)
- [Cyclone V GX/GT/SX/ST 收发器表](https://docs.altera.com/r/docs/683801/current/cyclone-v-device-datasheet/transceiver-specifications-for-cyclone-v-gx-gt-sx-and-st-devices)

# Trion LVDS TX：Interface Designer 的 fabric 接口

**适用目标**　elitestek / Trion / serdes。按 Trion 接口手册查 LVDS TX/RX 及串化比；若任务需要带 CDR 的 transceiver，另核对 part 表。

Trion 的接口块在 Efinity Interface Designer 配置。例为一条 LVDS TX lane。用户定义接口实例名，fabric signal 名随工程导出；TXP/TXN 在接口设计器绑定到物理球位。

## 用途

向 Interface Designer 配置的 LVDS 发送通道提供待串化的数据。本页示例在字时钟沿锁存发送字，让相邻字的交接有确定的采样时刻。

## 端口与参数

| 接口设计器角色 | 方向/位数 | 功能 |
|---|---|---|
| OUT[n-1:0] | fabric 到 TX，n 位 | 每个 SLOWCLK 接受一个并行字；n 为序列化因子，1 时旁路 |
| SLOWCLK | 入 1 | 锁存并行字的低速时钟 |
| FASTCLK | 入 1 | 串化数据使用的高速时钟，配置 PLL 和允许的连接 |
| TXP、TXN | 出，各 1 | 输出差分对，按 pinlist 落位 |

## 接线与时序

Interface Designer 里选 TX、具体引脚对和串化因子，再查看生成的 fabric 信号名。下例是核心逻辑在有效字钟沿前备好下一字的写法；latched_word 接生成的 OUT 总线，不在 fabric 再建一套高速移位器。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: TRION_LVDS_TX
// Module Name: trion_lvds_tx_example
// Description: Demonstrates serial/parallel conversion.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: TRION_LVDS_TX.md
// Dependencies: None
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: TRION_LVDS_TX
// 模块名称: trion_lvds_tx_example
// 模块说明: 向 Interface Designer 配置的 LVDS 发送通道提供待串化的数据。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: TRION_LVDS_TX.md
// 依赖文件: 无
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module trion_lvds_tx_example
(
	//----------------时钟与复位----------------//
	input wire i_word_clk,                      // 并行字时钟

	//-----------------串并转换-----------------//
	input wire i_pattern_enable,                // 允许装载测试图样
	input wire [7:0] i_next_word,               // 等待载入的并行字
	output reg [7:0] o_latched_word             // 在字时钟域保存的并行字
);

	//-------------主要任务处理区域-------------//
	// 业务侧寄存并行字；Interface Designer 的 OUT 连接此寄存器。
	always@(posedge i_word_clk)begin
		if(i_pattern_enable)o_latched_word <= i_next_word;
	end
endmodule
```

## 输入与预期

![本例时序](trion_lvds_tx-timing.svg)

[WaveDrom 源文件](trion_lvds_tx-timing.json)

输入在采样沿前稳定。输出按沿后值显示，使能低时保持上次结果。

发送每字仅一个 1 的 walking-one 训练图样，确认各 OUT 位在串行线上所在位槽。随后送 0x53、0xA6（8 位配置）检验跨字拼接和 P/N 极性。只在接收端已定字边界时比较；FASTCLK/SLOWCLK 的比例与沿关系按具体串化配置限制。

[Efinix Trion Interfaces UG · LVDS TX Table 36/37](https://www.efinixinc.com/docs/trion-interfaces-ug-v8.5.pdf#page=61)

### 本系列依据

- [易灵思系列及 Efinity 工具入口](https://www.elitestek.com/index.html)
- [Trion I/O 与 DDIO](https://www.efinixinc.com/docs/trion-interfaces-ug-v8.5.pdf)
- [Trion 原语表](https://www.efinixinc.com/docs/efinity-quantum-primitives-ug-v4.4.pdf)
- [Efinity FIFO IP 与版本说明](https://www.efinixinc.com/support/ip/fifo.php)

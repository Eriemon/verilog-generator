# 双向管脚的驱动、释放与回读

**适用目标**　microsemi / PolarFire / io。Libero I/O 宏查 `INBUF_DIFF` 等合法标准；IOD gearing 通过对应 I/O Configurator 生成。 下例为接口设计或推断接法，是否能映射取决于该料号和配置。

## 用途

让同一组管脚在发送和接收之间换向，并将管脚实际电平回读到逻辑。适合共享数据线，切换方向时须给双方留出释放时间。

## 端口与参数

| 用户端口 | 方向与位宽 | 使用条件 |
|---|---|---|
| io_pad | 顶层双向 1 位 | 约束到实际 bank 的物理脚 |
| tx_data、tx_enable | 输入，各 1 位 | 驱动期间保持数据，撤销使能后交出总线 |
| rx_data | 输出 1 位 | 回读真实管脚；异步数据另行同步 |

## 接线与时序

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: bidirectional-pad
// Module Name: bidirectional_pad_example
// Description: Demonstrates pin buffering.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: bidirectional-pad.md
// Dependencies: None
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: bidirectional-pad
// 模块名称: bidirectional_pad_example
// 模块说明: 让同一组管脚在发送和接收之间换向，并将管脚实际电平回读到逻辑。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: bidirectional-pad.md
// 依赖文件: 无
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module bidirectional_pad_example
(
	//---------------管脚缓冲接口---------------//
	input wire i_tx_enable,                     // 输出驱动使能
	input wire i_tx_data,                       // 送往输出缓冲的数据
	inout wire io_pad,                          // 板级双向管脚
	output wire o_rx_data                       // 由输入缓冲采得的电平
);

	//---------------其他信号连线---------------//
	// 三态推断只在物理管脚边界，接收路径回读实际线电平。
	assign io_pad = i_tx_enable ? i_tx_data : 1'bz;

	//---------------输出信号连线---------------//
	// 将双向管脚实际电平送回接收侧。
	assign o_rx_data = io_pad;
endmodule
```

## 输入与预期

![本例时序](bidirectional-pad-timing.svg)

[WaveDrom 源文件](bidirectional-pad-timing.json)

外部未驱动且无上拉，关闭发送时焊盘高阻。

对端释放、本端使能时分别驱动 0 和 1，检查 pad 与回读。撤销本端使能并由对端拉低，应读 0；双方释放且无上下拉时不检查确定值。开漏输出的 tx_data 恒为 0，靠释放表示 1。若生成 IP 的使能叫三态控制，先用真值表确认是否应取反。

### 本系列依据

- [PolarFire / PolarFire SoC Macro Library](https://www.microchip.com/content/dam/mchp/documents/FPGA/swdocs/libero/pf_mlg_2025_2.pdf)
- [PolarFire 控制器与 XCVR 发布资料](https://ww1.microchip.com/downloads/aemdocuments/documents/fpga/core-docs/Libero/pf_launch/Tool/libero_soc_polarfire_release_notes.pdf)

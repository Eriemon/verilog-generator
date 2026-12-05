# 电平、事件和多位数据：选择可验证的 CDC 连接

**适用目标**　altera / Cyclone V / cdc。RTL 同步链标记为同步器并在 Quartus 检查 metastability 报告；跨域字流用双时钟 FIFO，分别约束读写时钟。 下例为接口设计或推断接法，是否能映射取决于该料号和配置。

下面的双寄存器结构适用于能持续足够久的单比特。普通数据总线、窄脉冲和 FIFO 指针各有不同传输条件。厂商有专用宏时，先匹配其功能，再决定是否用下面的推断结构。

## 用途

在目的时钟域可靠地观察能保持多个周期的单比特状态，例如外设就绪标志。本页给出两级寄存器的 RTL 接法；窄事件和多位事务需要各自的传输协议。

## 端口与参数

| 信号 | 域/宽度 | 要求 |
|---|---|---|
| src_level | 源域 1 位 | 源端寄存后送出，避免组合毛刺 |
| dst_clk | 目的时钟 | 两级均使用同一边沿 |
| sync_meta | 目的域第一级 | 只扇出到下一同步级，不能直接驱动状态机 |
| synced | 目的域末级 | 后续逻辑只使用末级 |
| 多位事件负载 | 源寄存器组 | 单次握手方案中，在返回 ack 前保持整个载荷 |

## 接线与时序

在目标工具中为同步链使用该族识别方法，复核 CDC 报告和物理放置。下例没有复位，先等待两个目的沿。事件可用请求 toggle 加返回 ack：源只在 req==ack_sync 时翻转；目的端发现 req_sync 改变时接收一次再回送 ack。两边初始 toggle 一致，复位期间停发。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。其中`synced` 对应 `o_synced_level`。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: cdc
// Module Name: cdc_example
// Description: Demonstrates clock-domain crossing.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: cdc.md
// Dependencies: None
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: cdc
// 模块名称: cdc_example
// 模块说明: 在目的时钟域可靠地观察能保持多个周期的单比特状态，例如外设就绪标志。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: cdc.md
// 依赖文件: 无
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module cdc_example
(
	//----------------目的时钟域----------------//
	input wire i_dst_clk,                       // 目的域同步链采样时钟

	//-----------------源时钟域-----------------//
	input wire i_src_level,                     // 来自源时钟域的异步电平

	//----------------目的时钟域----------------//
	output reg o_synced_level                   // 目的域使用的同步后电平
);

	//----------------寄存器信号----------------//
	// 在目的时钟域保存异步电平的第一级采样值。
	reg reg_sync_meta;                          // 第一级采样值，供目的域下一时钟沿使用

	//-------------主要任务处理区域-------------//
	// reg_sync_meta 是异步采样级。目的域后级只消费 o_synced_level。
	always@(posedge i_dst_clk)begin
		reg_sync_meta <= i_src_level;
	end

	// 将第一级采样结果再寄存一拍，供目的域逻辑使用。
	always@(posedge i_dst_clk)begin
		o_synced_level <= reg_sync_meta;
	end
endmodule
```

## 输入与预期

![本例时序](cdc-timing.svg)

[WaveDrom 源文件](cdc-timing.json)

初态已稳定为低；源在第②个目的沿之前拉高并保持。理想采样下，两级同步在第③沿后输出高。

目的沿 D0 前使输入由 0 变 1 并保持，D0 后 sync_meta=1，D1 后 synced=1；贴边翻转允许多等一拍。一个短脉冲完全落在两沿之间可能丢失，必须无损时换握手或 FIFO。不要给一条 8 位计数值分别加八个双触发器后直接当作原子快照。

[AMD CDC 宏分类](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/Xilinx-Parameterized-Macros) · [Quartus 同步链识别](https://docs.altera.com/r/docs/683323/18.1/quartus-prime-standard-edition-user-guide-design-recommendations/identifying-synchronizers-for-metastability-analysis)

### 本系列依据

- [Cyclone V 嵌入存储](https://docs.altera.com/r/docs/683375/current/cyclone-v-device-handbook-volume-1-device-interfaces-and-integration/embedded-memory-features)
- [Cyclone V 器件手册](https://community.altera.com/t5/s/jgyke29768/attachments/jgyke29768/fpga-device/81205/1/cyclone5_handbook.pdf)
- [Cyclone V GX/GT/SX/ST 收发器表](https://docs.altera.com/r/docs/683801/current/cyclone-v-device-datasheet/transceiver-specifications-for-cyclone-v-gx-gt-sx-and-st-devices)

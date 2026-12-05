# GTP_INBUFDS / GTP_OUTBUFT：差分接收与三态输出

**适用目标**　pangomicro / Logos2 / io。`GTP_INBUF`；请使用 UG040006 的 I/O bank 和电平表，特别核对差分终端。

本页是两个独立的 I/O 单元。差分对输出单比特内部信号；三态输出在引脚上切换驱动和高阻。

## 用途

把板外一对互补差分信号接收为一个内部逻辑位。适合普通差分数据或源同步接口的输入端，需按板级电气标准选择管脚对和终端。 本页还用 GTP_OUTBUFT 演示另一条发送线如何释放输出。

## 端口与参数

| formal | 类型 | 接线 |
|---|---|---|
| GTP_INBUFDS.I、IB | 入，各 1 位 | 分别连接差分 P、N 引脚；极性反接会反相 |
| GTP_INBUFDS.O | 出 1 位 | 组合差分判决，供 fabric 或输入寄存器使用 |
| GTP_OUTBUFT.I | 入 1 位 | 待送管脚的数据 |
| GTP_OUTBUFT.T、O | 入/出，各 1 位 | T=1 关闭驱动，O 接顶层物理管脚 |
| IOSTANDARD、TERM_DIFF | 字符串参数 | 电平与端接依据 bank、板级电路和具体型号选定 |

## 接线与时序

差分口和三态口下面分属不同引脚。若用户信号 tx_enable 为高驱动，则将其取反接 T。真正的双向总线还需要输入读回路径，采用该族的双向 I/O 单元。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_INBUFDS
// Module Name: gtp_inbufds_example
// Description: Uses GTP_INBUFDS, GTP_OUTBUFT for pin buffering.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_INBUFDS.md
// Dependencies: GTP_INBUFDS, GTP_OUTBUFT
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_INBUFDS
// 模块名称: gtp_inbufds_example
// 模块说明: 把板外一对互补差分信号接收为一个内部逻辑位。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_INBUFDS.md
// 依赖文件: GTP_INBUFDS、GTP_OUTBUFT
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_inbufds_example
(
	//---------------管脚缓冲接口---------------//
	input wire i_rx_p,                          // I：差分输入 P 管脚
	input wire i_rx_n,                          // IB：差分输入 N 管脚，与 I 成对
	input wire i_tx_bit,                        // I：fabric 要输出到共享管脚的数据位
	input wire i_tx_enable,                     // 输出驱动使能
	output wire o_rx_bit,                       // O：差分判决结果，送入 fabric
	output wire o_shared_pad                    // O：物理共享输出，释放期间由外设或偏置决定电平
);

	//--------------模块实例化区域--------------//
	// 差分正负脚保持原始极性。
	GTP_INBUFDS u_rx(
		.I(i_rx_p),                             // 1 位，差分输入 P 管脚。
		.IB(i_rx_n),                            // 1 位，差分输入 N 管脚，与 I 成对。
		.O(o_rx_bit)                            // 1 位，差分判决结果，送入 fabric。
	);
	// FPGA 释放共享线后，板上其他器件才能驱动。
	GTP_OUTBUFT u_tx(
		.I(i_tx_bit),                           // 1 位，fabric 要输出到共享管脚的数据位。
		.T(!i_tx_enable),                       // 1 位，高值关断输出，故用驱动使能的反相信号。
		.O(o_shared_pad)                        // 1 位，物理共享输出，释放期间由外设或偏置决定电平。
	);
endmodule
```

## 输入与预期

![本例时序](gtp_inbufds-timing.svg)

[WaveDrom 源文件](gtp_inbufds-timing.json)

差分输入互补；输入缓冲的输出随正端电平变化。

输入 10、01，分别读 1、0；相等或未知的差分输入不作为有效数据。输出侧 tx_enable=1 时传 0、1，再令 tx_enable=0，无外部驱动时读 Z。若有上拉，板端会读到 1，此时检查的是禁驱动而非电平必须等于 Z。

[Logos GTP I/O 原语表](https://pangomicro.com/en/uploads/41390768_1711095922.pdf)；formal 来自 PDS 2022.2-SP6.10。

### 本系列依据

- [Logos2 GTP 分类与 FIFO18K_E1](https://www.pangomicro.com/en/uploads/67142089_1729131824.pdf)
- [Logos2 数据手册](https://www.pangomicro.com/en/uploads/13964872_1729131653.pdf)
- [PG2L/PG2T DDR 引脚表](https://www.pangomicro.com/en/uploads/17503246_1729499157.pdf)

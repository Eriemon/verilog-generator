# HME FIFO IP：跨两个时钟交付有序数据

**适用目标**　hercules / HME-H7 / fifo。需要 FIFO 时先确认 H7 IP 目录支持的时钟模式；无对应 IP 时使用同步 FIFO 或带 Gray 指针的跨域 FIFO 并核对 EMB 映射。

厂商 FIFO 指南的普通 fabric 异步接口。Wizard 可生成同步、异步、带 AHB 或带首字预显的不同配置。确认所选 part 的配置器支持此接口后使用下面的绑定。顶层模块名由工程命名。

## 用途

通过 HME 配置器生成异步 FIFO，将生产端的数据按原顺序交给另一个时钟域。适合读数据有独立返回时刻的接口，本例使用 rd_ack 判定哪一拍可以取数。

## 端口与参数

| formal | 方向/位数 | 事务语义 |
|---|---|---|
| wclk、wrst_n | 写域输入，各 1 位 | 低有效写侧复位 |
| rclk、rrst_n | 读域输入，各 1 位 | 低有效读侧复位 |
| wdata、wen、wfull | 数据入 wr_dw 位、使能入、满出 | 写域确认一次真实写入 |
| rdata、ren、rempty | 数据出 rd_dw 位、使能入、空出 | 读域申请消费，rdata 由 FIFO 提供 |
| rd_ack、wr_ack | 可选输出，各 1 位 | 分别指示有效读数据与已接受写请求；依生成配置启用 |
| wclr、rclr | 可选输入，各 1 位 | 所属时钟域的同步清除，与两侧低有效复位分开 |

## 接线与时序

本例将生成 IP 命名为 hme_fifo_async_u8，选异步双时钟、读写均为 8 位、普通读模式，打开 rd_ack，关闭可选清除端口。将该配置生成的 HDL 与本模块一同编译。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。其中`q` 对应 `o_read_data`。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: HME_FIFO
// Module Name: hme_fifo_example
// Description: Uses hme_fifo_async_u8 for FIFO transfers.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: HME_FIFO.md
// Dependencies: hme_fifo_async_u8
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: HME_FIFO
// 模块名称: hme_fifo_example
// 模块说明: 通过 HME 配置器生成异步 FIFO，将生产端的数据按原顺序交给另一个时钟域。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: HME_FIFO.md
// 依赖文件: hme_fifo_async_u8
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module hme_fifo_example
(
	//------------------写端口------------------//
	input wire i_wr_clk,                        // wclk：写接口所属时钟
	input wire i_wr_rst_n,                      // wrst_n：写侧低有效复位

	//-----------------队列事务-----------------//
	input wire [7:0] i_byte,                    // wdata：本配置写入一个 8 位字节
	input wire i_valid,                         // 当前数据有效

	//------------------读端口------------------//
	input wire i_rd_clk,                        // rclk：读接口所属时钟，允许独立于写钟
	input wire i_rd_rst_n,                      // rrst_n：读侧低有效复位

	//-----------------队列事务-----------------//
	input wire i_read_slot_free,                // 读侧可保存下一笔返回值

	//------------------写端口------------------//
	output wire o_wfull,                        // wfull：写域满标志，高时关闭 wen

	//------------------读端口------------------//
	output wire o_rempty,                       // rempty：读域空标志，高时禁止读

	//-----------------队列事务-----------------//
	output wire [7:0] o_read_data,              // rdata：当前读返回的 8 位字节
	output wire o_q_valid                       // rd_ack：启用该可选端口后，指示 rdata 有效
);

	//--------------模块实例化区域--------------//
	// hme_fifo_async_u8：通过 HME 配置器生成异步 FIFO，将生产端的数据按原顺序交给另一个时钟域。
	hme_fifo_async_u8 u_fifo(
		.wclk(i_wr_clk),                        // 1 位，写接口所属时钟。
		.wrst_n(i_wr_rst_n),                    // 1 位，写侧低有效复位。
		.wdata(i_byte),                         // 8 位，本配置写入一个 8 位字节。
		.wen(i_valid && !o_wfull),              // 1 位，源有效且写域非满时发一次写请求。
		.wfull(o_wfull),                        // 1 位，写域满标志，高时关闭 wen。
		.rclk(i_rd_clk),                        // 1 位，读接口所属时钟，允许独立于写钟。
		.rrst_n(i_rd_rst_n),                    // 1 位，读侧低有效复位。
		.ren(i_read_slot_free && !o_rempty),    // 1 位，接收槽可用且非空时才发读请求。
		.rempty(o_rempty),                      // 1 位，读域空标志，高时禁止读。
		.rdata(o_read_data),                    // 8 位，当前读返回的 8 位字节。
		.rd_ack(o_q_valid)                      // 1 位，启用该可选端口后，指示 rdata 有效。
	);
endmodule
```

## 输入与预期

![本例时序](hme_fifo-timing.svg)

[WaveDrom 源文件](hme_fifo-timing.json)

写入 A5、3C 后等非空，再发两个读请求。列为有效事件，跨时钟的等待间隔省略；读值在各自返回有效时观察。

复位两域并释放，写钟连续接收 0x27、0xB4。读侧 rempty 撤销后逐次读，在 rd_ack 的两个采样点应得到 27、B4。用计分板按成功请求推进。测试两域清除时先停止流量；若只清一个指针而另一端继续读写，必须按手册恢复一致状态后再开放。

[厂商 FIFO 功能与可选引脚](https://en.hercules-micro.com/index/index/community_d?id=16) · [HME FIFO 用户指南 §§3–5、生成目录](https://en.hercules-micro.com/public/uploads/20230129/06cc8f6b550bc158e9fb9bfa0117268f.pdf)

### 本系列依据

- [H7P20 型号及封装对照、EMB/IO/PLL 指南](https://www.hercules-micro.com/index/index/core?id=16)
- [HME IP 目录及适用器件](https://en.hercules-micro.com/index/index/community)

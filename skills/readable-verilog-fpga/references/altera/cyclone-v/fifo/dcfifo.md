# DCFIFO：把写域的字交给独立读域

**适用目标**　altera / Cyclone V / fifo。SCFIFO 或 DCFIFO IP；核对 show-ahead 与 q 输出寄存对读延迟的影响。

示例设置两个时钟、相同端口宽度、16 字深、每字 8 位，普通读模式（lpm_showahead="OFF"）。SCFIFO 为单时钟接口，不能照抄这里的双钟端口。

## 用途

在互相独立的写时钟和读时钟之间缓存有序数据流。适合接收时钟与业务时钟不同的接口，各侧用本域空满标志推进自己的事务。

## 端口与参数

| formal 或参数 | 类型 | 本例用法 |
|---|---|---|
| wrclk、wrreq、data | 入 1、1、8 | 写沿仅在 wrreq 且未满时接收一个字 |
| wrfull | 出 1 | 只在 wrclk 域决定是否允许写 |
| rdclk、rdreq | 入，各 1 位 | rdreq 只在本域非空时申请读 |
| rdempty、q | 出 1、8 | empty 属于读域；普通模式的 q 对应先前的有效读请求 |
| aclr | 入 1 | 高电平清指针和状态；释放按生成核的同步选项处理 |
| lpm_numwords、lpm_width、lpm_widthu | 16、8、4 | 要求深度和计数位宽相容，wrusedw/rdusedw 仅在各自时钟域使用 |

## 接线与时序

下例为等宽实例的主要绑定。若选 show-ahead=ON，非空时 q 已是队首，消费者采样队首的同一沿给 rdreq 以弹出；OFF 模式须按 IP 输出级数延后 data_valid。两种模式的 testbench 不能通用一个固定拍号。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。其中`din` 对应 `i_write_data`、`q` 对应 `o_read_data`。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: dcfifo
// Module Name: dcfifo_example
// Description: Uses dcfifo for FIFO transfers.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: dcfifo.md
// Dependencies: dcfifo
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: dcfifo
// 模块名称: dcfifo_example
// 模块说明: 在互相独立的写时钟和读时钟之间缓存有序数据流。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: dcfifo.md
// 依赖文件: dcfifo
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module dcfifo_example
(
	//----------------时钟与复位----------------//
	input wire i_reset,                         // aclr：高有效清 FIFO 控制状态，释放时按核配置同步

	//------------------写端口------------------//
	input wire i_wclk,                          // wrclk：写域上升沿接收数据

	//------------------读端口------------------//
	input wire i_rclk,                          // rdclk：独立读域时钟

	//------------------写端口------------------//
	input wire i_push,                          // 请求追加一个字

	//------------------读端口------------------//
	input wire i_pop,                           // 请求取出队首字

	//-----------------队列事务-----------------//
	input wire [7:0] i_write_data,              // data：待写的 8 位数据
	output wire o_full,                         // wrfull：写域满标志，高时停止接收
	output wire o_empty,                        // rdempty：读域空标志，高时禁止弹出
	output wire [7:0] o_read_data               // q：8 位读数据，按配置的读延迟取样
);

	//--------------模块实例化区域--------------//
	// 复位释放由所选 IP 同步选项和两域控制共同保证。
	dcfifo #(
		.lpm_numwords(16),                      // 参数，FIFO 深度为 16 个字。
		.lpm_width(8),                          // 参数，写读同宽，每字 8 位。
		.lpm_widthu(4),                         // 参数，计数接口宽 4 位；满状态另查 wrfull。
		.lpm_showahead("OFF")                   // 参数，OFF 选普通读，先请求再取得数据。
	)u_queue(
		.aclr(i_reset),                         // 1 位，高有效清 FIFO 控制状态，释放时按核配置同步。
		.wrclk(i_wclk),                         // 1 位，写域上升沿接收数据。
		.wrreq(i_push && !o_full),              // 1 位，仅在写请求且队列未满时写入。
		.data(i_write_data),                    // 8 位，待写的 8 位数据。
		.wrfull(o_full),                        // 1 位，写域满标志，高时停止接收。
		.rdclk(i_rclk),                         // 1 位，独立读域时钟。
		.rdreq(i_pop && !o_empty),              // 1 位，仅在读请求且非空时消费一个字。
		.rdempty(o_empty),                      // 1 位，读域空标志，高时禁止弹出。
		.q(o_read_data)                         // 8 位，8 位读数据，按配置的读延迟取样。
	);
endmodule
```

## 输入与预期

![本例时序](dcfifo-timing.svg)

[WaveDrom 源文件](dcfifo-timing.json)

写入 A5、3C 后等非空，再发两个读请求。列为有效事件，跨时钟的等待间隔省略；读值在各自返回有效时观察。

先写 0x11、0x22，暂停写钟，给足读域同步时间。读端看到非空后发两次合法请求，在配置指定的读延迟取样，应得到 11、22。只写不读直到 wrfull，再多给一次 push；恢复读操作后不得出现额外的字。关闭一侧时钟的复位场景按核手册的要求测试。

[Altera FIFO IP](https://docs.altera.com/r/docs/683522/24.2/fifo-intel-fpga-ip-user-guide/fifo-intel-fpga-ip-user-guide) · [普通/show-ahead 的标志及数据延迟](https://docs.altera.com/r/docs/683522/24.2/fifo-intel-fpga-ip-user-guide/fifo-output-status-flag-and-latency)

### 本系列依据

- [Cyclone V 嵌入存储](https://docs.altera.com/r/docs/683375/current/cyclone-v-device-handbook-volume-1-device-interfaces-and-integration/embedded-memory-features)
- [Cyclone V 器件手册](https://community.altera.com/t5/s/jgyke29768/attachments/jgyke29768/fpga-device/81205/1/cyclone5_handbook.pdf)
- [Cyclone V GX/GT/SX/ST 收发器表](https://docs.altera.com/r/docs/683801/current/cyclone-v-device-datasheet/transceiver-specifications-for-cyclone-v-gx-gt-sx-and-st-devices)

# GTP_FIFO18K_E1：独立时钟下写入和读出两个字

**适用目标**　pangomicro / Logos2 / fifo。`GTP_FIFO18K_E1` 有专用宽度和写入限制；混合位宽或字节写使能查可替代的 RAM 配置。

Logos2 专用 FIFO。示例使用 8 位数据、关闭额外的读输出寄存器，写域与读域独立。物理总线为 36 位，8 位模式只使用低 8 位。

## 用途

将生产端写入的数据按原顺序交给独立读时钟域。适合两个时钟之间的连续字流缓冲；写侧按 FULL 接受数据，读侧按 EMPTY 决定能否取下一字。

## 端口与参数

| formal/参数 | 方向或值 | 数据通路 |
|---|---|---|
| DI、DO | 入/出，各 36 位 | 本例 DI[7:0] 放数据，高位补零，只检查 DO[7:0] |
| WCLK、WCE | 入，各 1 位 | WCLK 上升沿 WCE=1 执行写；用本域 FULL 门控 |
| RCLK、RCE | 入，各 1 位 | RCLK 上升沿 RCE=1 执行读；用本域 EMPTY 门控 |
| FULL、EMPTY | 出，各 1 位 | 满由写域消费，空由读域消费 |
| RST、ORCE | 入，各 1 位 | RST 高复位，ORCE 为额外输出寄存器使能；本例固定 1 |
| DATA_WIDTH、DO_REG | 8、0 | 读出仍为同步读，DO_REG=1 还要计入输出寄存级 |
| USE_EMPTY、USE_FULL | 均设 1 | 本例用空满标志门控。PDS 此版本默认值均为 0，保持默认会破坏该接法。 |

## 接线与时序

sys_reset 要满足器件对两时钟和复位脉宽的要求，复位期间禁止请求。对外可用 ready=!FULL。标准读模式应在一次有效 RCE 后向下游交付 DO；不能直接用 !EMPTY 当作当前 DO 已有效。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_FIFO18K_E1
// Module Name: gtp_fifo18k_e1_example
// Description: Uses GTP_FIFO18K_E1 for FIFO transfers.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_FIFO18K_E1.md
// Dependencies: GTP_FIFO18K_E1
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_FIFO18K_E1
// 模块名称: gtp_fifo18k_e1_example
// 模块说明: 将生产端写入的数据按原顺序交给独立读时钟域。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_FIFO18K_E1.md
// 依赖文件: GTP_FIFO18K_E1
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_fifo18k_e1_example
(
	//------------------写端口------------------//
	input wire i_wclk,                          // WCLK：写域时钟，上升沿判定写请求

	//------------------读端口------------------//
	input wire i_rclk,                          // RCLK：读域时钟，上升沿判定读请求

	//------------------写端口------------------//
	input wire i_wr_req,                        // 请求写入队列

	//------------------读端口------------------//
	input wire i_rd_req,                        // 请求读取队首数据

	//----------------时钟与复位----------------//
	input wire i_reset,                         // RST：高有效复位，两侧复位期间停止访问

	//------------------写端口------------------//
	input wire [7:0] i_wr_data,                 // 写请求提交的数据

	//-----------------队列事务-----------------//
	output wire o_full,                         // FULL：写域满标志，高时停止写入
	output wire o_empty,                        // EMPTY：读域空标志，高时停止读出

	//------------------读端口------------------//
	output wire [7:0] o_rd_data                 // 读通路返回的数据
);

	//-----------------其他信号-----------------//
	// i_wr_req 和 i_rd_req 分别属于两个时钟域。
	wire [35:0] fifo_q;                         // 与 FIFO 物理读口同宽的数据字

	//--------------模块实例化区域--------------//
	// GTP_FIFO18K_E1：将生产端写入的数据按原顺序交给独立读时钟域。
	GTP_FIFO18K_E1 #(
		.DATA_WIDTH(8),                         // 参数，每字 8 位，原语物理数据口仍为 36 位。
		.DO_REG(0),                             // 参数，0 关闭额外的输出流水，保留同步读。
		.USE_EMPTY(1),                          // 参数，启用读侧空标志，EMPTY 供读门控。
		.USE_FULL(1),                           // 参数，启用写侧满标志，FULL 供写门控。
		.SYNC_FIFO("FALSE")                     // 参数，FALSE 选择异步 FIFO，写钟和读钟独立。
	)u_queue(
		.WCLK(i_wclk),                          // 1 位，写域时钟，上升沿判定写请求。
		.WCE(i_wr_req && !o_full),              // 1 位，写请求且本域未满时接收一个字。
		.DI({28'b0, i_wr_data}),                // 36 位，28 个高位补零，低 8 位为待写字节。
		.RCLK(i_rclk),                          // 1 位，读域时钟，上升沿判定读请求。
		.RCE(i_rd_req && !o_empty),             // 1 位，读请求且读域非空时弹出一个字。
		.DO(fifo_q),                            // 36 位，36 位物理读口，本例只消费低 8 位。
		.ORCE(1'b1),                            // 1 位，输出寄存使能恒高；当前未启用额外寄存级。
		.RST(i_reset),                          // 1 位，高有效复位，两侧复位期间停止访问。
		.FULL(o_full),                          // 1 位，写域满标志，高时停止写入。
		.EMPTY(o_empty),                        // 1 位，读域空标志，高时停止读出。
		.ALMOST_FULL(),                         // 1 位，未用提前满阈值告警，输出留空。
		.ALMOST_EMPTY()                         // 1 位，未用提前空阈值告警，输出留空。
	);

	//---------------输出信号连线---------------//
	// 从物理读总线截取逻辑数据字。
	assign o_rd_data = fifo_q[7:0];
endmodule
```

## 输入与预期

![本例时序](gtp_fifo18k_e1-timing.svg)

[WaveDrom 源文件](gtp_fifo18k_e1-timing.json)

写入 A5、3C 后等非空，再发两个读请求。列为有效事件，跨时钟的等待间隔省略；读值在各自返回有效时观察。 对照 PDS《DRM Based RAM IP》UG041002 第 56、58–59 页图 2-32、2-35 和 2-36；标志延迟取决于所选域与配置。

| 本域采样沿 | 沿前输入与标志 | 沿后检查 |
|---|---|---|
| 写沿 W0 | WCE=1、FULL=0、DI=A5 | 入队 A5 |
| 写沿 W1 | WCE=1、FULL=0、DI=3C | 入队 3C |
| 读沿 R0 | 等 EMPTY 撤销，RCE=1 | DO[7:0]=A5 |
| 下个读沿 R1 | EMPTY=0、RCE=1 | DO[7:0]=3C |

W0 与 R0 之间的时间包含读域同步延迟；表中只列有效交付事件。

两个连续有效写沿送 A5、3C。读时钟较慢：先等 EMPTY 实际撤销，然后给两个有效读沿，沿后应依次见 A5、3C。再次等待 EMPTY，保持 rd_req=1 时 RCE 应为 0。用不等周期重跑；不要指定“写后下一读沿一定非空”。PDS 仿真需按生成的文件列表包含全局 GRS 实例。

[Logos2 GTP 指南 · FIFO18K_E1](https://www.pangomicro.com/en/uploads/67142089_1729131824.pdf#page=153)；端口核对版本为 PDS 2022.2-SP6.10。

### 本系列依据

- [Logos2 GTP 分类与 FIFO18K_E1](https://www.pangomicro.com/en/uploads/67142089_1729131824.pdf)
- [Logos2 数据手册](https://www.pangomicro.com/en/uploads/13964872_1729131653.pdf)
- [PG2L/PG2T DDR 引脚表](https://www.pangomicro.com/en/uploads/17503246_1729499157.pdf)

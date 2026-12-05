# GTP_RAM32X2DP

**适用目标**　Pango Titan2 / lutram。

用 CLM 分布式 RAM 实现 32 × 2 存储。读写地址独立。读地址改变后输出经组合延迟更新，可在用户侧另行寄存。

## 用途

用 CLM 分布式 RAM 保存 32 个 2 位条目，适合可在运行时更新的标志表或小型状态表。读地址与写地址独立，查询逻辑可在更新一个条目时查看另一条目。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_RAM32X2DP
// Module Name: gtp_ram32x2dp_example
// Description: Uses GTP_RAM32X2DP for distributed RAM access.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_RAM32X2DP.md
// Dependencies: GTP_RAM32X2DP
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_RAM32X2DP
// 模块名称: gtp_ram32x2dp_example
// 模块说明: 用 CLM 分布式 RAM 保存 32 个 2 位条目，适合可在运行时更新的标志表或小型状态表。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_RAM32X2DP.md
// 依赖文件: GTP_RAM32X2DP
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_ram32x2dp_example
(
	//--------------分布式存储访问--------------//
	output wire [1:0] o_data,                   // DO：当前读地址的组合输出
	input wire [1:0] i_data,                    // DI：写沿前稳定的载荷

	//------------------读端口------------------//
	input wire [4:0] i_rd_addr,                 // RADDR：独立的异步读字地址

	//------------------写端口------------------//
	input wire [4:0] i_wr_addr,                 // WADDR：同步写字地址

	//----------------时钟与复位----------------//
	input wire i_clk,                           // WCLK：上升沿提交写操作

	//--------------分布式存储访问--------------//
	input wire i_write                          // WE：高时允许本次写
);

	//--------------模块实例化区域--------------//
	// GTP_RAM32X2DP：用 CLM 分布式 RAM 保存 32 个 2 位条目，适合可在运行时更新的标志表或小型状态表。
	GTP_RAM32X2DP #(
		.INIT_0(32'b0),                         // 参数，初始化第 0 个数据位平面的全部字。
		.INIT_1(32'b0)                          // 参数，初始化第 1 个数据位平面的全部字。
	)u_core(
		.DO(o_data),                            // 2 位，当前读地址的组合输出。
		.DI(i_data),                            // 2 位，写沿前稳定的载荷。
		.RADDR(i_rd_addr),                      // 5 位，独立的异步读字地址。
		.WADDR(i_wr_addr),                      // 5 位，同步写字地址。
		.WCLK(i_clk),                           // 1 位，上升沿提交写操作。
		.WE(i_write)                            // 1 位，高时允许本次写。
	);
endmodule
```

## 输入与预期

地址 0 初始为 0，给地址 1 写入 1。关闭写使能后依次选择地址 1、0，输出应为 1、0。图中写沿观察同址输出时，取沿后稳定值。

![本例时序](gtp_ram32x2dp-timing.svg) · [时序图源文件](gtp_ram32x2dp-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_RAM32X2DP.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

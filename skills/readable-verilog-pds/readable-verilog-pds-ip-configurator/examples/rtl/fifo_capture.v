`timescale 1ns / 1ps

////////////////////////////////////English///////////////////////////////////////
// Company:         VerilogGenerator project
// Engineer:        PDS example maintainers
// Create Date:     2026/12/06
// Design Name:     fifo_capture
// Module Name:     fifo_capture
// Description:     Common-clock FIFO with registered transfer probes.
// Simulations:     tb_fifo_capture
// Referrences:     PDS skill examples
// Dependencies:    sample_fifo.v
// Version:         1.0
// Revision Date:   2026/12/06
// History:
// 2026/12/06       1.0   Document the example interface and cycle behavior.
///////////////////////////////////Chinese////////////////////////////////////////
// 版权归属:        VerilogGenerator 项目
// 开发人员:        PDS 示例维护者
// 创建日期:        2026年12月06日
// 设计名称:        fifo_capture
// 模块名称:        fifo_capture
// 模块说明:        在同一上升沿记录读写是否被接受，供网表调试采样。
// 仿真工程:        tb_fifo_capture
// 参考资料:        PDS 技能示例
// 依赖文件:        sample_fifo.v
// 当前版本:        1.0
// 修订日期:        2026年12月06日
// 修订历史:
// 2026年12月06日   1.0   记录接口、采样和输出行为。

module fifo_capture
(
	//-----------------全局信号-----------------//
	input wire i_clk,                           // FIFO 与事务探针的共同时钟
	input wire i_rst,                           // 高有效同步复位

	//-----------------写入接口-----------------//
	// 同一采样沿提交写请求和对应的数据字。
	input wire i_wr_en,                         // 当前拍的写请求
	input wire [31:0] i_wr_data,                // 请求写入的字

	//-----------------用户接口-----------------//
	// full 指示本拍能否写入，write_accepted 记录上一采样沿的结果。
	output wire o_full,                         // FIFO 满，拒绝新写入
	output reg o_write_accepted,                // 上一采样沿接受了写入

	//-----------------读取接口-----------------//
	// 读请求与对应的 32 位读出数据。
	input wire i_rd_en,                         // 当前拍的读请求
	output wire [31:0] o_rd_data,               // 读出的完整数据字

	//-----------------用户接口-----------------//
	// empty 指示本拍能否读取，read_accepted 记录上一采样沿的结果。
	output wire o_empty,                        // FIFO 空，拒绝读取
	output reg o_read_accepted                  // 上一采样沿接受了读取
);

	//--------------模块实例化信号--------------//
	// IP 的读写使能也作为两个事务探针的采样输入。
	wire write_fire;                            // 送入 IP 的有效写使能
	wire read_fire;                             // 送入 IP 的有效读使能

	// 引出可选预警用于核对 IP 接口；本封装只用实际满、空标志控制事务。
	wire unused_almost_full;                    // 接近满阈值指示
	wire unused_almost_empty;                   // 接近空阈值指示

	//-----------------信号连线-----------------//
	// 满时禁止写入，防止写地址回绕后覆盖尚未读出的首字。
	assign write_fire = i_wr_en && !o_full && !i_rst;

	// 空时禁止读取，读探针只记录实际送入 FIFO 的有效使能。
	assign read_fire = i_rd_en && !o_empty && !i_rst;

	//-----------------输出处理-----------------//
	// 记录复位之外被 FIFO 接受的写请求。
	always@(posedge i_clk)begin
		if(i_rst)o_write_accepted <= 1'b0;
		else o_write_accepted <= write_fire;
	end

	// 记录复位之外被 FIFO 接受的读请求。
	always@(posedge i_clk)begin
		if(i_rst)o_read_accepted <= 1'b0;
		else o_read_accepted <= read_fire;
	end

	//----------------模块实例化----------------//
	// 绑定新生成的同钟 FIFO；本设计只消费满、空标志。
	sample_fifo u_fifo(
		.clk(i_clk),
		.rst(i_rst),
		.wr_en(write_fire),
		.wr_data(i_wr_data),
		.wr_full(o_full),
		.rd_en(read_fire),
		.rd_data(o_rd_data),
		.rd_empty(o_empty),
		.almost_full(unused_almost_full),
		.almost_empty(unused_almost_empty)
	);
endmodule

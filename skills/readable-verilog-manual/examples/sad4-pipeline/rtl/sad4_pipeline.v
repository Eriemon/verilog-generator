// Company: Unspecified
// Engineer: Codex
// Create Date: 2026-12-31
// Design Name: Four-lane SAD pipeline
// Module Name: sad4_pipeline
// Description: Sum four absolute differences in three pipeline stages.
// Simulations: Icarus Verilog, tb_sad4_pipeline
// Referrences: ../docs/spec/spec.json
// Dependencies: sad_abs_diff
// Version: 1.0
// Revision Date: 2026-12-31
// History: 2026-12-31 1.0 Codex - Sum four absolute differences in three pipeline stages.
// 版权归属: 未指定
// 开发人员: Codex
// 创建日期: 2026-12-31
// 设计名称: 四路像素绝对差和流水线
// 模块名称: sad4_pipeline
// 模块说明: 三级流水计算四路像素绝对差之和。
// 仿真工程: Icarus Verilog，tb_sad4_pipeline
// 参考资料: ../docs/spec/spec.json
// 依赖文件: sad_abs_diff
// 当前版本: 1.0
// 修订日期: 2026-12-31
// 修订历史: 2026-12-31 1.0 Codex 三级流水计算四路像素绝对差之和。
`timescale 1ns/1ps
module sad4_pipeline
(
	//----------------时钟与复位----------------//
	input wire [0:0] i_clk,                     // 上升沿采样时钟
	input wire [0:0] i_rst,                     // 同步高有效复位

	//-----------------像素输入-----------------//
	input wire [0:0] i_valid,                   // 四对像素同时有效
	input wire [31:0] i_a,                      // 当前像素组，低字节为通道零
	input wire [31:0] i_b,                      // 参考像素组，低字节为通道零

	//-----------------结果输出-----------------//
	output reg [0:0] o_valid,                   // 本拍绝对差和有效
	output reg [9:0] o_sad                      // 无效拍保持上次结果
);

	//--------------模块实例化信号--------------//
	// 第一级各字节通道的无符号绝对差。
	wire [7:0] diff_0;
	wire [7:0] diff_1;
	wire [7:0] diff_2;
	wire [7:0] diff_3;

	//----------------寄存器信号----------------//
	// 有效位独立推进，不能用当前输入使能冻结在途数据。
	reg [0:0] reg_diff_valid;
	reg [0:0] reg_pair_valid;

	// 第二级部分和各保留一位进位。
	reg [8:0] reg_pair_low;
	reg [8:0] reg_pair_high;

	//-------------输出信号处理区域-------------//
	// 输出标志标记第三级实际写入的拍次。
	always@(posedge i_clk)begin
		if(i_rst)o_valid <= 1'b0;
		else o_valid <= reg_pair_valid;
	end

	// 两个部分和扩展后相加，空拍不覆盖上次有效结果。
	always@(posedge i_clk)begin
		if(i_rst)o_sad <= 10'd0;
		else if(reg_pair_valid)o_sad <= {1'b0, reg_pair_low} + {1'b0, reg_pair_high};
	end

	//-------------主要任务处理区域-------------//
	// 第一级有效位与四个子模块的输出同步。
	always@(posedge i_clk)begin
		if(i_rst)reg_diff_valid <= 1'b0;
		else reg_diff_valid <= i_valid;
	end

	// 第二级有效位在输入空拍时仍接收上一级标记。
	always@(posedge i_clk)begin
		if(i_rst)reg_pair_valid <= 1'b0;
		else reg_pair_valid <= reg_diff_valid;
	end

	// 通道零与通道一相加，最大为 510。
	always@(posedge i_clk)begin
		if(i_rst)reg_pair_low <= 9'd0;
		else if(reg_diff_valid)reg_pair_low <= {1'b0, diff_0} + {1'b0, diff_1};
	end

	// 同拍合并通道二与通道三。
	always@(posedge i_clk)begin
		if(i_rst)reg_pair_high <= 9'd0;
		else if(reg_diff_valid)reg_pair_high <= {1'b0, diff_2} + {1'b0, diff_3};
	end

	//--------------模块实例化区域--------------//
	// 通道 0 同时采入两组数据的第 0 个字节。
	sad_abs_diff u_diff_0(
		.i_clk(i_clk),                          // input [0:0]，上升沿采样时钟
		.i_rst(i_rst),                          // input [0:0]，同步高有效复位
		.i_valid(i_valid),                      // input [0:0]，本对像素有效
		.i_a(i_a[7:0]),                         // input [7:0]，当前像素
		.i_b(i_b[7:0]),                         // input [7:0]，参考像素
		.o_diff(diff_0)                         // output [7:0]，寄存的无符号绝对差
	);

	// 通道 1 同时采入两组数据的第 1 个字节。
	sad_abs_diff u_diff_1(
		.i_clk(i_clk),                          // input [0:0]，上升沿采样时钟
		.i_rst(i_rst),                          // input [0:0]，同步高有效复位
		.i_valid(i_valid),                      // input [0:0]，本对像素有效
		.i_a(i_a[15:8]),                        // input [7:0]，当前像素
		.i_b(i_b[15:8]),                        // input [7:0]，参考像素
		.o_diff(diff_1)                         // output [7:0]，寄存的无符号绝对差
	);

	// 通道 2 同时采入两组数据的第 2 个字节。
	sad_abs_diff u_diff_2(
		.i_clk(i_clk),                          // input [0:0]，上升沿采样时钟
		.i_rst(i_rst),                          // input [0:0]，同步高有效复位
		.i_valid(i_valid),                      // input [0:0]，本对像素有效
		.i_a(i_a[23:16]),                       // input [7:0]，当前像素
		.i_b(i_b[23:16]),                       // input [7:0]，参考像素
		.o_diff(diff_2)                         // output [7:0]，寄存的无符号绝对差
	);

	// 通道 3 同时采入两组数据的第 3 个字节。
	sad_abs_diff u_diff_3(
		.i_clk(i_clk),                          // input [0:0]，上升沿采样时钟
		.i_rst(i_rst),                          // input [0:0]，同步高有效复位
		.i_valid(i_valid),                      // input [0:0]，本对像素有效
		.i_a(i_a[31:24]),                       // input [7:0]，当前像素
		.i_b(i_b[31:24]),                       // input [7:0]，参考像素
		.o_diff(diff_3)                         // output [7:0]，寄存的无符号绝对差
	);
endmodule

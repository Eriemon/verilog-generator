// Company: Unspecified
// Engineer: Codex
// Create Date: 2026-12-31
// Design Name: Unsigned pixel difference
// Module Name: sad_abs_diff
// Description: Register one unsigned absolute pixel difference.
// Simulations: Icarus Verilog, tb_sad4_pipeline
// Referrences: ../docs/spec/spec.json
// Dependencies: None
// Version: 1.0
// Revision Date: 2026-12-31
// History: 2026-12-31 1.0 Codex - Register one unsigned absolute pixel difference.
// 版权归属: 未指定
// 开发人员: Codex
// 创建日期: 2026-12-31
// 设计名称: 单路像素绝对差
// 模块名称: sad_abs_diff
// 模块说明: 比较两个无符号像素并寄存绝对差。
// 仿真工程: Icarus Verilog，tb_sad4_pipeline
// 参考资料: ../docs/spec/spec.json
// 依赖文件: 无
// 当前版本: 1.0
// 修订日期: 2026-12-31
// 修订历史: 2026-12-31 1.0 Codex 比较两个无符号像素并寄存绝对差。
`timescale 1ns/1ps
module sad_abs_diff
(
	//----------------时钟与复位----------------//
	input wire [0:0] i_clk,                     // 上升沿采样时钟
	input wire [0:0] i_rst,                     // 同步高有效复位

	//-----------------像素输入-----------------//
	input wire [0:0] i_valid,                   // 本对像素有效
	input wire [7:0] i_a,                       // 当前像素
	input wire [7:0] i_b,                       // 参考像素

	//-----------------结果输出-----------------//
	output reg [7:0] o_diff                     // 寄存的无符号绝对差
);

	//-------------输出信号处理区域-------------//
	// 比较后由较大像素减去较小像素，避免无符号下溢。
	always@(posedge i_clk)begin
		if(i_rst)o_diff <= 8'd0;
		else if(i_valid)o_diff <= i_a >= i_b ? i_a - i_b:i_b - i_a;
	end
endmodule

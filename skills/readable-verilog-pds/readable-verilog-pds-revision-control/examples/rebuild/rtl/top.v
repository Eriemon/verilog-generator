`timescale 1ns / 1ps

////////////////////////////////////English///////////////////////////////////////
// Company:         VerilogGenerator project
// Engineer:        PDS example maintainers
// Create Date:     2026/12/06
// Design Name:     top
// Module Name:     top
// Description:     Sample d over two rising edges.
// Simulations:     tb_top
// Referrences:     PDS skill examples
// Dependencies:    None
// Version:         1.0
// Revision Date:   2026/12/06
// History:
// 2026/12/06       1.0   Document the example interface and cycle behavior.
///////////////////////////////////Chinese////////////////////////////////////////
// 版权归属:        VerilogGenerator 项目
// 开发人员:        PDS 示例维护者
// 创建日期:        2026年12月06日
// 设计名称:        top
// 模块名称:        top
// 模块说明:        两级寄存器依次采入 d，第二级输出前一拍的样本。
// 仿真工程:        tb_top
// 参考资料:        PDS 技能示例
// 依赖文件:        None
// 当前版本:        1.0
// 修订日期:        2026年12月06日
// 修订历史:
// 2026年12月06日   1.0   记录接口、采样和输出行为。

module top
(
	//-----------------全局信号-----------------//
	// 时钟输入，所有寄存器共享此上升沿。
	input wire clk,                             // 主采样时钟

	//-----------------用户接口-----------------//
	// 输入与可观测输出。
	input wire d,                               // 当前输入数据位
	output reg q                                // 最近完成的采样结果
);

	//----------------寄存器信号----------------//
	// 保存输入级采样值，在下一拍送入输出级。
	reg stage;                                  // 第一级输入样本

	//-------------主要任务处理区域-------------//
	// 第一级在每个上升沿采入 d。
	always@(posedge clk)begin
		stage <= d;
	end

	// 输出在上升沿更新，沿间保持。
	always@(posedge clk)begin
		q <= stage;
	end
endmodule

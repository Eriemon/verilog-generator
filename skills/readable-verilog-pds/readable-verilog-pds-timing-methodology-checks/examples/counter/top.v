`timescale 1ns / 1ps

////////////////////////////////////English///////////////////////////////////////
// Company:         VerilogGenerator project
// Engineer:        PDS example maintainers
// Create Date:     2026/12/06
// Design Name:     top
// Module Name:     top
// Description:     Count enabled rising edges with synchronous clear.
// Simulations:     PDS project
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
// 模块说明:        使能时递增，其他采样沿清零，保留内部反馈路径。
// 仿真工程:        PDS project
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
	input wire en,                              // 高电平启动计数
	output reg [7:0] q                          // 计数值，达到上限后回绕
);

	//-------------主要任务处理区域-------------//
	// 同步清零与累加共用同一个计数寄存器。
	always@(posedge clk)begin
		if(en)q <= q + 1'b1;
		else q <= 0;
	end
endmodule

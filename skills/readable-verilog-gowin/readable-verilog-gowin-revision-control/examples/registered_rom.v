`timescale 1ns/1ps

// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: Synchronous ROM example
// Module Name: registered_rom
// Description: Register the addressed byte on each rising clock edge.
// Simulations: Four-word read and hold test
// Referrences: None
// Dependencies: None
// Version: Unversioned
// Revision Date: 2026-12-06
// History: 2026-12-06, Codex: Document the ROM interface and declare the simulation time unit.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: 同步读 ROM 示例
// 模块名称: registered_rom
// 模块说明: 在时钟上升沿采样地址并更新输出字节。
// 仿真工程: 四字同步读与保持测试
// 参考资料: 无
// 依赖文件: 无
// 当前版本: Unversioned
// 修订日期: 2026-12-06
// 修订历史: 2026-12-06，Codex：补充接口说明和仿真时间单位。
module registered_rom
(
	//-----------------采样时钟-----------------//
	input wire clk,                             // 上升沿采样读地址

	//-----------------读取接口-----------------//
	input wire [1:0] addr,                      // 选择四个字节之一
	output reg [7:0] q                          // 上升沿后更新，两个上升沿之间保持
);

	//-------------输出信号处理区域-------------//
	// 按地址寄存读数；含未知位的地址使结果为未知。
	always@(posedge clk)begin
		case(addr)
			2'd0:q <= 8'h3c;
			2'd1:q <= 8'ha5;
			2'd2:q <= 8'h00;
			2'd3:q <= 8'hff;
			default:q <= 8'hxx;
		endcase
	end
endmodule

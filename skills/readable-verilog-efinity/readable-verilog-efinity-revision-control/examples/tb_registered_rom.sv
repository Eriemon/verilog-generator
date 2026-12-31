`timescale 1ns/1ps

// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: Synchronous ROM example
// Module Name: tb_registered_rom
// Description: Check four registered reads and three inter-edge holds.
// Simulations: tb_registered_rom
// Referrences: None
// Dependencies: registered_rom
// Version: Unversioned
// Revision Date: 2026-12-06
// History: 2026-12-06, Codex: Make address selection explicit and document sample timing.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: 同步读 ROM 示例
// 模块名称: tb_registered_rom
// 模块说明: 核对四次上升沿读数与三次边沿间输出保持。
// 仿真工程: tb_registered_rom
// 参考资料: 无
// 依赖文件: registered_rom
// 当前版本: Unversioned
// 修订日期: 2026-12-06
// 修订历史: 2026-12-06，Codex：显式截取地址位，记录激励与采样时序。
module tb_registered_rom;

	//--------------模块实例化信号--------------//
	// 驱动读地址与时钟，在采样沿之后观察 ROM 输出。
	reg [0:0] clk = 1'b0;                       // 首个跳变为上升沿
	reg [1:0] addr;                             // 在下降沿设置下一次读地址
	wire [7:0] q;                               // 被测模块的寄存输出

	//----------------寄存器信号----------------//
	// 保存四个地址的独立预期数据。
	reg [7:0] expected[0:3];                    // 按地址索引的期望字节

	//-----------------整数变量-----------------//
	// 同时索引预期表和当前检查的地址。
	integer index;                              // 从地址零遍历到地址三

	//-------------主要任务处理区域-------------//
	// 每五纳秒翻转时钟，形成十纳秒的读周期。
	always #5 clk = ~clk;

	//----------------初始化区域----------------//
	// 下降沿换地址，先查旧值保持，再在上升沿后比较新值。
	initial begin
		expected[0] = 8'h3c;
		expected[1] = 8'ha5;
		expected[2] = 8'h00;
		expected[3] = 8'hff;
		for(index = 0; index < 4; index = index + 1)begin
			// 换地址后仍应读到上一字；首次读取前没有可比较的旧值。
			@(negedge clk);
			addr = index[1:0];
			#1;
			if(index > 0 && q !== expected[index
			- 1])$fatal(1, "ROM_FAIL output changed before sampling edge at address %0d", index);
			// 留出非阻塞赋值更新的时间，再检查本次地址的读数。
			@(posedge clk);
			#1;
			if(q !== expected[index])$fatal(1, "ROM_FAIL addr=%0d expected=%h observed=%h", index, expected[index], q);
		end
		$display("ROM_PASS words=4 holds=3");
		$finish;
	end

	//--------------模块实例化区域--------------//
	// 连接被测 ROM 的采样时钟、读地址与观察端。
	registered_rom dut(
		.clk(clk),
		.addr(addr),
		.q(q)
	);
endmodule

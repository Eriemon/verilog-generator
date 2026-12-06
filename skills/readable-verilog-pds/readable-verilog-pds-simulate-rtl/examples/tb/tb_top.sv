`timescale 1ns / 1ps

////////////////////////////////////English///////////////////////////////////////
// Company:         VerilogGenerator project
// Engineer:        PDS example maintainers
// Create Date:     2026/12/06
// Design Name:     tb_top
// Module Name:     tb_top
// Description:     Check the second register against the preceding input sample.
// Simulations:     Icarus Verilog
// Referrences:     PDS skill examples
// Dependencies:    top.v
// Version:         1.0
// Revision Date:   2026/12/06
// History:
// 2026/12/06       1.0   Document the example interface and cycle behavior.
///////////////////////////////////Chinese////////////////////////////////////////
// 版权归属:        VerilogGenerator 项目
// 开发人员:        PDS 示例维护者
// 创建日期:        2026年12月06日
// 设计名称:        tb_top
// 模块名称:        tb_top
// 模块说明:        在下一拍核对流水输出，首拍只填充流水。
// 仿真工程:        Icarus Verilog
// 参考资料:        PDS 技能示例
// 依赖文件:        top.v
// 当前版本:        1.0
// 修订日期:        2026年12月06日
// 修订历史:
// 2026年12月06日   1.0   记录接口、采样和输出行为。

module tb_top;

	//----------------寄存器信号----------------//
	// 驱动采样时钟与待采样的数据位。
	reg clk;                                    // 测试时钟
	reg d;                                      // 当前驱动的数据位

	//-----------------其他信号-----------------//
	// 观察被测模块在当前采样时刻的输出。
	wire q;                                     // 第二级寄存器输出

	//-----------------整数变量-----------------//
	// 循环下标只用于枚举本轮激励。
	integer i;                                  // 激励序号

	//----------------寄存器信号----------------//
	// 保存测试台驱动值和比较所需的样本。
	reg [3:0] stimulus;                         // 按下标依次发送的测试位
	reg expected;                               // 前一拍已采样的数据

	//-------------主要任务处理区域-------------//
	// 每 5 ns 翻转一次采样时钟。
	always #5 begin
		clk = ~clk;
	end

	// 第一组输入填充流水，其余三个采样沿进行四态比较。
	initial begin
		clk = 0;
		d = 0;
		stimulus = 4'b0110;
		@(posedge clk);
		for(i = 0; i < 4; i = i + 1)begin
			@(negedge clk);
			d = stimulus[i];
			@(posedge clk);
			#1;
			if(i > 0 && q !== expected)$fatal(1, "sample %0d expected %b got %b", i, expected, q);
			expected = d;
		end
		$display("PASS tb_top: 3 comparisons");
		$finish;
	end

	//--------------模块实例化区域--------------//
	// 对拍使用设计的真实顶层。
	top dut(
		.clk(clk),
		.d(d),
		.q(q)
	);
endmodule

`timescale 1ns / 1ps

////////////////////////////////////English///////////////////////////////////////
// Company:         VerilogGenerator project
// Engineer:        PDS example maintainers
// Create Date:     2026/12/06
// Design Name:     lut_tb
// Module Name:     lut_tb
// Description:     Exercise all four values of a two-input AND lookup table.
// Simulations:     Icarus Verilog
// Referrences:     PDS skill examples
// Dependencies:    GTP_LUT2
// Version:         1.0
// Revision Date:   2026/12/06
// History:
// 2026/12/06       1.0   Document the example interface and cycle behavior.
///////////////////////////////////Chinese////////////////////////////////////////
// 版权归属:        VerilogGenerator 项目
// 开发人员:        PDS 示例维护者
// 创建日期:        2026年12月06日
// 设计名称:        lut_tb
// 模块名称:        lut_tb
// 模块说明:        检查 LUT 初始化数据与输入索引次序。
// 仿真工程:        Icarus Verilog
// 参考资料:        PDS 技能示例
// 依赖文件:        GTP_LUT2
// 当前版本:        1.0
// 修订日期:        2026年12月06日
// 修订历史:
// 2026年12月06日   1.0   记录接口、采样和输出行为。

module lut_tb;

	//----------------寄存器信号----------------//
	// 两位组合激励直接驱动 LUT 的两个输入。
	reg [1:0] ab;                               // I1 和 I0 组成的索引

	//-----------------其他信号-----------------//
	// 观察被测模块在当前采样时刻的输出。
	wire [0:0] y;                               // 当前查表输出

	//-----------------整数变量-----------------//
	// 循环下标只用于枚举本轮激励。
	integer i;                                  // 真值表行号

	//----------------初始化区域----------------//
	// 逐个驱动输入组合，在模型传播完成后比较。
	initial begin
		for(i = 0; i < 4; i = i + 1)begin
			ab = i[1:0];
			#1;
			if(y !== (& ab))$fatal(1, "ab=%b y=%b", ab, y);
		end
		$display("PASS LUT2: 4 comparisons");
		$finish;
	end

	//--------------模块实例化区域--------------//
	// 使用器件功能模型实现 AND 真值表。
	GTP_LUT2 #(
		.INIT(4'h8)
	)dut(
		.I0(ab[0]),
		.I1(ab[1]),
		.Z(y)
	);
endmodule

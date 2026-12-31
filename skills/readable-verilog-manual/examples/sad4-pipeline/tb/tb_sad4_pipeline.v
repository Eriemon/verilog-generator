// Company: Unspecified
// Engineer: Codex
// Create Date: 2026-12-31
// Design Name: SAD pipeline verification
// Module Name: tb_sad4_pipeline
// Description: Check sampled results and validity against the approved cases.
// Simulations: Icarus Verilog, tb_sad4_pipeline
// Referrences: ../docs/spec/spec.json
// Dependencies: sad4_pipeline, sad_abs_diff
// Version: 1.0
// Revision Date: 2026-12-31
// History: 2026-12-31 1.0 Codex - Check sampled results and validity against the approved cases.
// 版权归属: 未指定
// 开发人员: Codex
// 创建日期: 2026-12-31
// 设计名称: 四路绝对差和逐拍自检
// 模块名称: tb_sad4_pipeline
// 模块说明: 按规格逐拍检查有效位与绝对差和。
// 仿真工程: Icarus Verilog，tb_sad4_pipeline
// 参考资料: ../docs/spec/spec.json
// 依赖文件: sad4_pipeline, sad_abs_diff
// 当前版本: 1.0
// 修订日期: 2026-12-31
// 修订历史: 2026-12-31 1.0 Codex 按规格逐拍检查有效位与绝对差和。
`timescale 1ns/1ps
module tb_sad4_pipeline;

	//----------------寄存器信号----------------//
	// 时钟和同步复位由测试台驱动。
	reg [0:0] clk;
	reg [0:0] rst;

	// 下降沿安装本拍像素对及有效标志。
	reg [0:0] valid_in;
	reg [31:0] pixels_a;
	reg [31:0] pixels_b;

	//--------------模块实例化信号--------------//
	// 直接取自 DUT 的有效位和绝对差和。
	wire [0:0] valid_out;
	wire [9:0] sad_out;

	// 首次失配或超时时通知独立退出过程。
	event failed;

	//-----------------任务区域-----------------//
	// 顺序驱动一拍，在寄存器更新后核对两端口并打印实际值。
	task automatic check_cycle;

		//-----------------任务输入-----------------//
		input [39:0] case_id;                       // 最多五个 ASCII 字符
		input integer cycle;                        // 场景内从零计数
		input [0:0] reset_level;                    // 同步复位
		input [0:0] accept;                         // 输入有效
		input [31:0] sample_a;                      // 当前像素
		input [31:0] sample_b;                      // 参考像素
		input [0:0] expected_valid;                 // 沿后有效标志
		input [9:0] expected_sad;                   // 包括空拍保持值
		begin
			@(negedge clk);
			rst = reset_level;
			valid_in = accept;
			pixels_a = sample_a;
			pixels_b = sample_b;
			@(posedge clk);
			#1;
			if(valid_out !== expected_valid || sad_out !== expected_sad)begin
				$display("FAIL case=%0s cycle=%0d expected=%b,%0d actual=%b,%0d", case_id, cycle, expected_valid, expected_sad, valid_out, sad_out);
				-> failed;
			end else $display("RVG_TRACE {\"case\":\"%0s\",\"cycle\":%0d,\"outputs\":{\"o_valid\":%0d,\"o_sad\":%0d}}", case_id, cycle, valid_out, sad_out);
		end
	endtask

	//-------------主要任务处理区域-------------//
	// 仿真时钟周期为十纳秒。
	always #5 clk = ~clk;

	//----------------初始化区域----------------//
	// 先建立复位电平，再依据批准版检查点依次回放三个独立场景。
	initial begin
		clk = 1'b0;
		rst = 1'b1;
		valid_in = 1'b0;
		pixels_a = 32'd0;
		pixels_b = 32'd0;
		// 连续输入与数值边界。
		check_cycle("burst", 0, 1'b1, 1'b0, 32'h00000000, 32'h00000000, 1'b0, 10'd0);
		check_cycle("burst", 1, 1'b0, 1'b1, 32'h04030201, 32'h01020304, 1'b0, 10'd0);
		check_cycle("burst", 2, 1'b0, 1'b1, 32'hffffffff, 32'h00000000, 1'b0, 10'd0);
		check_cycle("burst", 3, 1'b0, 1'b1, 32'h80808080, 32'h80808080, 1'b1, 10'd8);
		check_cycle("burst", 4, 1'b0, 1'b0, 32'h00000000, 32'h00000000, 1'b1, 10'd1020);
		check_cycle("burst", 5, 1'b0, 1'b0, 32'h00000000, 32'h00000000, 1'b1, 10'd0);
		check_cycle("burst", 6, 1'b0, 1'b0, 32'h00000000, 32'h00000000, 1'b0, 10'd0);
		// 空拍传递与数据保持。
		check_cycle("gap", 0, 1'b1, 1'b0, 32'h00000000, 32'h00000000, 1'b0, 10'd0);
		check_cycle("gap", 1, 1'b0, 1'b1, 32'h80000000, 32'h00000000, 1'b0, 10'd0);
		check_cycle("gap", 2, 1'b0, 1'b0, 32'hffffffff, 32'h00000000, 1'b0, 10'd0);
		check_cycle("gap", 3, 1'b0, 1'b1, 32'h11223344, 32'h00220055, 1'b1, 10'd128);
		check_cycle("gap", 4, 1'b0, 1'b0, 32'h00000000, 32'h00000000, 1'b0, 10'd128);
		check_cycle("gap", 5, 1'b0, 1'b0, 32'h00000000, 32'h00000000, 1'b1, 10'd85);
		check_cycle("gap", 6, 1'b0, 1'b0, 32'h00000000, 32'h00000000, 1'b0, 10'd85);
		// 复位打断与首笔恢复。
		check_cycle("flush", 0, 1'b1, 1'b0, 32'h00000000, 32'h00000000, 1'b0, 10'd0);
		check_cycle("flush", 1, 1'b0, 1'b1, 32'h00000007, 32'h00000000, 1'b0, 10'd0);
		check_cycle("flush", 2, 1'b0, 1'b1, 32'h0000000b, 32'h00000000, 1'b0, 10'd0);
		check_cycle("flush", 3, 1'b0, 1'b1, 32'h0000000d, 32'h00000000, 1'b1, 10'd7);
		check_cycle("flush", 4, 1'b1, 1'b1, 32'h00000063, 32'h00000000, 1'b0, 10'd0);
		check_cycle("flush", 5, 1'b0, 1'b1, 32'h00000002, 32'h00000015, 1'b0, 10'd0);
		check_cycle("flush", 6, 1'b0, 1'b0, 32'h00000000, 32'h00000000, 1'b0, 10'd0);
		check_cycle("flush", 7, 1'b0, 1'b0, 32'h00000000, 32'h00000000, 1'b1, 10'd19);
		check_cycle("flush", 8, 1'b0, 1'b0, 32'h00000000, 32'h00000000, 1'b0, 10'd19);
		$display("PASS");
		$finish;
	end

	// 正常运行在 250 纳秒内结束，超过一微秒判为超时。
	initial begin
		#1000;
		$display("FAIL timeout");
		-> failed;
	end

	// 将 Icarus 的非零退出扩展与标准端口采样分开。
	initial begin
		@(failed);
		$finish_and_return(1);
	end

	//--------------模块实例化区域--------------//
	// 使用与规格完全相同的 DUT 端口顺序。
	sad4_pipeline u_dut(
		.i_clk(clk),                            // input [0:0]，上升沿采样时钟
		.i_rst(rst),                            // input [0:0]，同步高有效复位
		.i_valid(valid_in),                     // input [0:0]，四对像素同时有效
		.i_a(pixels_a),                         // input [31:0]，当前像素组，低字节为通道零
		.i_b(pixels_b),                         // input [31:0]，参考像素组，低字节为通道零
		.o_valid(valid_out),                    // output [0:0]，本拍绝对差和有效
		.o_sad(sad_out)                         // output [9:0]，无效拍保持上次结果
	);
endmodule

// Company: Unspecified
// Engineer: Codex
// Create Date: 2026-12-31
// Design Name: I2S transmitter acceptance
// Module Name: tb_i2s_tx
// Description: Verify the two sample widths with an independent slot index.
// Simulations: Icarus Verilog, tb_i2s_tx
// Referrences: ../docs/spec/spec.json
// Dependencies: i2s_tx
// Version: 1.0
// Revision Date: 2026-12-31
// History: 2026-12-31 1.0 Codex - Verify the two sample widths with an independent slot index.
// 版权归属: 未指定
// 开发人员: Codex
// 创建日期: 2026-12-31
// 设计名称: 双声道发送逐拍验证
// 模块名称: tb_i2s_tx
// 模块说明: 按时隙位置独立计算五个输出并逐拍检查。
// 仿真工程: Icarus Verilog，tb_i2s_tx
// 参考资料: ../docs/spec/spec.json
// 依赖文件: i2s_tx
// 当前版本: 1.0
// 修订日期: 2026-12-31
// 修订历史: 2026-12-31 1.0 Codex 按时隙位置独立计算五个输出并逐拍检查。
`timescale 1ns/1ps
module tb_i2s_tx;

	//----------------寄存器信号----------------//
	// 激励在系统时钟下降沿切换。
	reg [0:0] clk;
	reg [0:0] rst_n;
	reg [0:0] valid;
	reg [15:0] left_word;
	reg [15:0] right_word;

	//--------------模块实例化信号--------------//
	// 默认配置的五个观测点。
	wire [0:0] normal_bclk;
	wire [0:0] normal_ws;
	wire [0:0] normal_sd;
	wire [0:0] normal_stb;
	wire [0:0] normal_under;

	// 窄字长配置的五个观测点。
	wire [0:0] narrow_bclk;
	wire [0:0] narrow_ws;
	wire [0:0] narrow_sd;
	wire [0:0] narrow_stb;
	wire [0:0] narrow_under;

	//-----------------任务区域-----------------//
	// 每例独立复位。按绝对拍号定位时隙，避免复制 DUT 的移位逻辑。
	task automatic run_case;

		//-----------------任务输入-----------------//
		input integer scenario;                     // 0 完整帧，1 窄字长，2 首帧为空
		input integer cycles;                       // 本例系统时钟拍数

		//-----------------整数变量-----------------//
		// 位置按系统时钟、帧位、槽内位三种单位分别计算。
		integer k;
		integer first;
		integer div;
		integer bits;
		integer slot;
		integer j;

		//----------------寄存器信号----------------//
		// 用帧内位置选取期望样本位。
		reg [15:0] sample;
		reg [4:0] want;
		reg [4:0] got;
		begin
			first = scenario == 1 ? 1:3;
			div = scenario == 1 ? 2:4;
			bits = scenario == 1 ? 8:16;
			for(k = 0; k < cycles; k = k + 1)begin
				@(negedge clk);
				rst_n = k >= (scenario == 1 ? 1:2);
				valid = 0;
				left_word = 0;
				right_word = 0;
				if((scenario == 0 && k == 2) || (scenario == 2 && k == 8))begin
					valid = 1;
					left_word = 16'ha5c3;
					right_word = 16'h5a3c;
				end else if(scenario == 0 && k == 259)begin
					valid = 1;
					left_word = 16'h1111;
					right_word = 16'h2222;
				end else if(scenario == 1 && k == 1)begin
					valid = 1;
					left_word = 16'h0096;
					right_word = 16'h0069;
				end
				// 期望向量依次为位时钟、字选择、串行数据、帧首和欠载。
				want = 0;
				if(k >= first)begin
					slot =((k - first) / div) % 64;
					j = slot % 32;
					want[4] =((k - first) % div) >= div / 2;
					want[3] = slot >= 32;
					want[1] =((k - first) % (64 * div)) == 0;
					want[0] = want[1] && (scenario == 0 ? k == 259:k == first);
					sample = 0;
					if(scenario == 0)sample = want[3] ? 16'h5a3c:16'ha5c3;
					else if(scenario == 1 && k >= 129)sample = want[3] ? 16'h0069:16'h0096;
					if(j >= 1 && j <= bits)want[2] = sample[bits - j];
				end
				// 避开非阻塞更新区，在上升沿后一纳秒读取对应实例。
				@(posedge clk);
				#1;
				if(scenario == 1)got = {narrow_bclk, narrow_ws, narrow_sd, narrow_stb, narrow_under};
				else got = {normal_bclk, normal_ws, normal_sd, normal_stb, normal_under};
				if(got !== want)begin
					$display("FAIL case=%0d cycle=%0d expected=%b actual=%b", scenario, k, want, got);
					$finish_and_return(1);
				end
				$display("SAMPLE %0d %0d %b %b %h %h %b", scenario, k, rst_n, valid, left_word, right_word, got);
			end
			$display("CHECK case=%0d cycles=%0d", scenario, cycles);
		end
	endtask

	//-------------主要任务处理区域-------------//
	// 十纳秒时钟仅用于功能仿真。
	always #5 clk = ~clk;

	//----------------初始化区域----------------//
	// 三例依次回放，前一例全部通过才继续。
	initial begin
		clk = 0;
		rst_n = 0;
		valid = 0;
		left_word = 0;
		right_word = 0;
		run_case(0, 272);
		run_case(1, 212);
		run_case(2, 14);
		$display("PASS");
		$finish;
	end

	// 等待时间超过全部样本所需的时间即终止。
	initial begin
		#10000;
		$display("FAIL timeout");
		$finish_and_return(1);
	end

	//--------------模块实例化区域--------------//
	// 16 位样本，每位 4 个系统时钟。
	i2s_tx #(
		.C_SAMPLE_BITS(16),
		.C_BCLK_DIV(4)
	)u_normal(
		.i_clk(clk),                            // input [0:0]，上升沿采样时钟
		.i_rst_n(rst_n),                        // input [0:0]，同步低有效复位
		.i_audio_left(left_word[15:0]),         // input [C_SAMPLE_BITS - 1:0]，左声道补码
		.i_audio_right(right_word[15:0]),       // input [C_SAMPLE_BITS - 1:0]，右声道补码
		.i_audio_valid(valid),                  // input [0:0]，同拍提交左右样本
		.o_i2s_bclk(normal_bclk),               // output [0:0]，位时钟
		.o_i2s_ws(normal_ws),                   // output [0:0]，声道选择
		.o_i2s_sd(normal_sd),                   // output [0:0]，串行数据
		.o_frame_stb(normal_stb),               // output [0:0]，帧首指示
		.o_underrun(normal_under)               // output [0:0]，欠载指示
	);

	// 8 位样本，每位 2 个系统时钟。
	i2s_tx #(
		.C_SAMPLE_BITS(8),
		.C_BCLK_DIV(2)
	)u_narrow(
		.i_clk(clk),                            // input [0:0]，上升沿采样时钟
		.i_rst_n(rst_n),                        // input [0:0]，同步低有效复位
		.i_audio_left(left_word[7:0]),          // input [C_SAMPLE_BITS - 1:0]，左声道补码
		.i_audio_right(right_word[7:0]),        // input [C_SAMPLE_BITS - 1:0]，右声道补码
		.i_audio_valid(valid),                  // input [0:0]，同拍提交左右样本
		.o_i2s_bclk(narrow_bclk),               // output [0:0]，位时钟
		.o_i2s_ws(narrow_ws),                   // output [0:0]，声道选择
		.o_i2s_sd(narrow_sd),                   // output [0:0]，串行数据
		.o_frame_stb(narrow_stb),               // output [0:0]，帧首指示
		.o_underrun(narrow_under)               // output [0:0]，欠载指示
	);
endmodule

`timescale 1ns/1ns

// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: AXI-Stream packet meter
// Module Name: tb_axis_packet_meter
// Description: Check accepted beats, stalls, clears and saturation.
// Simulations: Icarus Verilog
// Referrences: axis_packet_meter.v
// Dependencies: axis_packet_meter
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Fail immediately on a mismatch or timeout.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: AXI-Stream 包计数器
// 模块名称: tb_axis_packet_meter
// 模块说明: 核对握手、停顿、清零和饱和后的计数。
// 仿真工程: Icarus Verilog
// 参考资料: axis_packet_meter.v
// 依赖文件: axis_packet_meter
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：首次失配或超时立即报告失败并退出。
module tb_axis_packet_meter;
	//-----------------激励信号-----------------//
	// 在采样沿前建立输入。
	reg clk;                                    // 周期 10 ns 的测试时钟
	reg rst_n;                                  // 低有效异步复位
	reg valid;                                  // 发送端声明数据有效
	reg ready;                                  // 接收端可接受本拍
	reg last;                                   // 当前传输为包尾
	reg clear;                                  // 同步清空累计值
	reg [3:0] keep;                             // 每位选择一个有效字节

	//-----------------观测信号-----------------//
	// 从公开端口采样两个饱和计数。
	wire [31:0] packets;                        // 已完成的数据包数
	wire [31:0] bytes_seen;                     // 累计有效字节数

	//-----------------整数变量-----------------//
	// 记录当前检查序号以定位首次失配。
	integer checks;                             // 已执行的计数比较次数

	//--------------模块实例化区域--------------//
	// 连接独立驱动端与被测计量器的输出端口。
	axis_packet_meter dut (
		.i_axis_aclk(clk),
		.i_axis_arstn(rst_n),
		.i_axis_tvalid(valid),
		.i_axis_tready(ready),
		.i_axis_tlast(last),
		.i_axis_tkeep(keep),
		.i_clear(clear),
		.o_packet_count(packets),
		.o_byte_count(bytes_seen)
	);

	//-----------------测试时钟-----------------//
	// 每 5 ns 翻转时钟，使驱动与反馈采样落在不同边沿。
	always #5 clk = ~clk;

	//---------------局部任务区域---------------//
	// 比较两个输出计数，遇到错误立即记录首个失配。
	task check_outputs;
		//----------------计数检查点----------------//
		// 由场景独立给出沿后期望。
		input [31:0] expected_packets;              // 本拍期望的数据包数
		input [31:0] expected_bytes;                // 本拍期望的有效字节数
		begin
			checks = checks + 1;
			if (packets !== expected_packets || bytes_seen !== expected_bytes) begin
				$display("METER_FAIL");
				$display("sample=%0d expected=(%h,%h) actual=(%h,%h)",
						checks, expected_packets, expected_bytes, packets, bytes_seen);
				$finish_and_return(1);
			end
		end
	endtask

	// 下降沿施加一组激励，下一上升沿后核对计数。
	task tick;
		//-----------------接口激励-----------------//
		// 在下一次采样沿前同时驱动本组输入。
		input drive_valid;                          // 驱动有效
		input drive_ready;                          // 驱动接收就绪
		input drive_last;                           // 驱动包尾
		input drive_clear;                          // 驱动同步清零
		input [3:0] drive_keep;                     // 驱动有效字节掩码
		//----------------计数检查点----------------//
		// 由场景独立给出沿后期望。
		input [31:0] expected_packets;              // 本拍期望的数据包数
		input [31:0] expected_bytes;                // 本拍期望的有效字节数
		begin
			@(negedge clk);
			valid = drive_valid; ready = drive_ready; last = drive_last; clear = drive_clear; keep = drive_keep;
			@(posedge clk);
			#1 check_outputs(expected_packets, expected_bytes);
		end
	endtask

	//-----------------测试激励-----------------//
	// 依次检查复位、连续接受、清零和接近饱和时的计数。
	initial begin
		clk = 0; rst_n = 1; valid = 0; ready = 0; last = 0; clear = 0; keep = 0;
		checks = 0;
		#1 rst_n = 0;
		#1 check_outputs(0, 0);
		@(negedge clk); rst_n = 1;

		// 只有完成握手的传输拍进入流水，计数在下一上升沿可见。
		tick(1,0,1,0,4'b1011,0,0);
		tick(1,1,1,0,4'b1011,0,0);
		tick(1,1,0,0,4'b0101,1,3);
		tick(0,1,1,0,4'b1111,1,5);
		tick(1,1,1,0,4'b0000,1,5);
		tick(0,1,0,0,4'b0000,2,5);

		// 清零与新握手同拍，前一拍还有待处理的计数事件。
		tick(1,1,1,0,4'b0111,2,5);
		tick(1,1,1,1,4'b1111,0,0);
		tick(0,1,0,0,4'b0000,0,0);

		// 预置接近上限的计数值，直接验证越界时的输出钳位。
		dut.reg_byte_total = 32'hffff_fffd;
		dut.reg_frame_total = 32'hffff_ffff;
		tick(1,1,1,0,4'b1111,32'hffff_ffff,32'hffff_fffd);
		tick(1,1,1,0,4'b0100,32'hffff_ffff,32'hffff_ffff);
		tick(0,1,0,0,4'b0000,32'hffff_ffff,32'hffff_ffff);
		rst_n = 0;
		#1 check_outputs(0, 0);
		$display("METER_PASS");
		$display("checks=%0d", checks);
		$finish;
	end

	// 若采样时钟停止，独立超时路径使仿真返回失败。
	initial begin
		#1000;
		$display("METER_FAIL");
		$display("timeout");
		$finish_and_return(1);
	end
endmodule

// Company: Unspecified
// Engineer: Codex
// Create Date: 2026-12-31
// Design Name: Stereo I2S transmitter
// Module Name: i2s_tx
// Description: Reference implementation of the published I2S example contract.
// Simulations: Icarus Verilog, tb_i2s_tx
// Referrences: ../docs/spec/spec.json
// Dependencies: None
// Version: 1.0
// Revision Date: 2026-12-31
// History: 2026-12-31 1.0 Codex - Reference implementation of the published I2S example contract.
// 版权归属: 未指定
// 开发人员: Codex
// 创建日期: 2026-12-31
// 设计名称: 双声道 I2S 发送器
// 模块名称: i2s_tx
// 模块说明: 依据示例规格重建的双声道串行发送参考实现。
// 仿真工程: Icarus Verilog，tb_i2s_tx
// 参考资料: ../docs/spec/spec.json
// 依赖文件: 无
// 当前版本: 1.0
// 修订日期: 2026-12-31
// 修订历史: 2026-12-31 1.0 Codex 依据示例规格重建的双声道串行发送参考实现。
`timescale 1ns/1ps
module i2s_tx #(
	//---------------配置参数区域---------------//
	parameter integer C_SAMPLE_BITS = 16,       // 单声道字长，8 至 24 位
	parameter integer C_BCLK_DIV = 4            // 每位的系统时钟数，2 至 1024 的偶数
)
(
	//----------------时钟与复位----------------//
	input wire [0:0] i_clk,                     // 上升沿采样时钟
	input wire [0:0] i_rst_n,                   // 同步低有效复位

	//-----------------样本输入-----------------//
	input wire [C_SAMPLE_BITS - 1:0] i_audio_left, // 左声道补码
	input wire [C_SAMPLE_BITS - 1:0] i_audio_right, // 右声道补码
	input wire [0:0] i_audio_valid,             // 同拍提交左右样本

	//-----------------串行输出-----------------//
	output reg [0:0] o_i2s_bclk,                // 位时钟
	output reg [0:0] o_i2s_ws,                  // 低为左声道，高为右声道
	output reg [0:0] o_i2s_sd,                  // 各时隙先发零，再从最高位发送

	//------------------帧指示------------------//
	output reg [0:0] o_frame_stb,               // 帧起始脉冲
	output reg [0:0] o_underrun                 // 欠载时复用旧帧
);

	//---------------配置参数区域---------------//
	// 每个时隙先发一位零，余下三十一位由样本和尾部零占用。
	localparam integer PAD = 31 - C_SAMPLE_BITS;
	localparam [9:0] HALF_LAST = C_BCLK_DIV / 2 - 1;
	localparam [9:0] PERIOD_LAST = C_BCLK_DIV - 1;

	//-----------------计数信号-----------------//
	// 分频相位和当前发出的帧位。
	reg [9:0] div_cnt;
	reg [5:0] bit_idx;

	//----------------寄存器信号----------------//
	// 暂存最近一对未发送的样本。
	reg [C_SAMPLE_BITS - 1:0] sample_left;
	reg [C_SAMPLE_BITS - 1:0] sample_right;
	reg [0:0] sample_pending;

	// 帧副本用于重发，移位副本用于逐位输出。
	reg [63:0] frame_data;
	reg [63:0] shift_reg;

	//-----------------其他信号-----------------//
	// 全部时序过程仅使用系统时钟，位动作由使能控制。
	wire [0:0] advance;
	wire [0:0] boundary;
	wire [63:0] packed_word;
	wire [63:0] next_frame;

	//---------------其他信号连线---------------//
	// 用沿前计数定位帧首和后续位周期。
	assign advance = div_cnt == HALF_LAST;
	assign boundary = advance && bit_idx == 6'd63;

	// 先选择沿前样本或旧帧，后续写入不会影响本次选择。
	assign packed_word = {1'b0, sample_left, {PAD {1'b0}}, 1'b0, sample_right, {PAD {1'b0}}};
	assign next_frame = sample_pending ? packed_word:frame_data;

	//-------------输出信号处理区域-------------//
	// 位时钟在半周期末拉低，在整周期末拉高。
	always@(posedge i_clk)begin
		if(!i_rst_n)o_i2s_bclk <= 1'b0;
		else if(advance)o_i2s_bclk <= 1'b0;
		else if(div_cnt == PERIOD_LAST)o_i2s_bclk <= 1'b1;
	end

	// 从位 31 切换至位 32 时进入右声道，帧首回到左声道。
	always@(posedge i_clk)begin
		if(!i_rst_n)o_i2s_ws <= 1'b0;
		else if(boundary)o_i2s_ws <= 1'b0;
		else if(advance && bit_idx == 6'd31)o_i2s_ws <= 1'b1;
	end

	// 帧首输出延迟位，其余位置取移位副本最高位。
	always@(posedge i_clk)begin
		if(!i_rst_n)o_i2s_sd <= 1'b0;
		else if(boundary)o_i2s_sd <= 1'b0;
		else if(advance)o_i2s_sd <= shift_reg[63];
	end

	// 帧首标志仅持续一个系统时钟周期。
	always@(posedge i_clk)begin
		if(!i_rst_n)o_frame_stb <= 1'b0;
		else o_frame_stb <= boundary;
	end

	// 同拍写入只服务于未来的帧，欠载判断读取旧标志。
	always@(posedge i_clk)begin
		if(!i_rst_n)o_underrun <= 1'b0;
		else o_underrun <= boundary && !sample_pending;
	end

	//-------------主要任务处理区域-------------//
	// 相位计数按分频参数回绕。
	always@(posedge i_clk)begin
		if(!i_rst_n)div_cnt <= 10'd0;
		else if(div_cnt == PERIOD_LAST)div_cnt <= 10'd0;
		else div_cnt <= div_cnt + 10'd1;
	end

	// 初值 63 使第一次推进直接进入第 0 位。
	always@(posedge i_clk)begin
		if(!i_rst_n)bit_idx <= 6'd63;
		else if(advance)bit_idx <= bit_idx + 6'd1;
	end

	// 左右声道同拍采入，连续写入时保留最后一对。
	always@(posedge i_clk)begin
		if(!i_rst_n)sample_left <= 0;
		else if(i_audio_valid)sample_left <= i_audio_left;
	end

	// 右声道与左声道共用提交条件。
	always@(posedge i_clk)begin
		if(!i_rst_n)sample_right <= 0;
		else if(i_audio_valid)sample_right <= i_audio_right;
	end

	// 帧首消耗旧样本后，如有新样本则保持待发。
	always@(posedge i_clk)begin
		if(!i_rst_n)sample_pending <= 1'b0;
		else if(i_audio_valid)sample_pending <= 1'b1;
		else if(boundary)sample_pending <= 1'b0;
	end

	// 只在有效帧首更新可重放副本。
	always@(posedge i_clk)begin
		if(!i_rst_n)frame_data <= 64'd0;
		else if(boundary && sample_pending)frame_data <= packed_word;
	end

	// 位 0 已输出，装载时提前移掉第一位。
	always@(posedge i_clk)begin
		if(!i_rst_n)shift_reg <= 64'd0;
		else if(boundary)shift_reg <= {next_frame[62:0], 1'b0};
		else if(advance)shift_reg <= {shift_reg[62:0], 1'b0};
	end
endmodule

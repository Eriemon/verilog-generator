`timescale 1ns / 1ps

////////////////////////////////////English///////////////////////////////////////
// Company:         VerilogGenerator project
// Engineer:        PDS example maintainers
// Create Date:     2026/12/06
// Design Name:     tb_fifo_capture
// Module Name:     tb_fifo_capture
// Description:     Verify capacity, ordering and transfer probes at the clock edge.
// Simulations:     XSim functional simulation with generated FIFO and device models
// Referrences:     PDS skill examples
// Dependencies:    fifo_capture.v, sample_fifo.v, GTP_GRS
// Version:         1.0
// Revision Date:   2026/12/06
// History:
// 2026/12/06       1.0   Document the example interface and cycle behavior.
///////////////////////////////////Chinese////////////////////////////////////////
// 版权归属:        VerilogGenerator 项目
// 开发人员:        PDS 示例维护者
// 创建日期:        2026年12月06日
// 设计名称:        tb_fifo_capture
// 模块名称:        tb_fifo_capture
// 模块说明:        连续写满 512 字，再读空，逐字核对数据及边界请求。
// 仿真工程:        XSim 功能仿真，使用生成的 FIFO 和器件模型
// 参考资料:        PDS 技能示例
// 依赖文件:        fifo_capture.v, sample_fifo.v, GTP_GRS
// 当前版本:        1.0
// 修订日期:        2026年12月06日
// 修订历史:
// 2026年12月06日   1.0   记录接口、采样和输出行为。

module tb_fifo_capture;

	//-----------------激励信号-----------------//
	// 在下降沿改变控制和数据，上升沿后读取非阻塞赋值结果。
	reg [0:0] clk;                              // 测试时钟
	reg [0:0] rst;                              // 高有效同步复位
	reg [0:0] wr_en;                            // 写请求
	reg [0:0] rd_en;                            // 读请求
	reg [31:0] wr_data;                         // 当前写入的 32 位字
	reg [31:0] index;                           // 无符号数据序号，与 32 位校验字同宽

	//-----------------实例连线-----------------//
	// 观察队列状态、读出字及两个事务探针。
	wire [31:0] rd_data;                        // FIFO 返回的数据字
	wire [0:0] full;                            // 满标志
	wire [0:0] empty;                           // 空标志
	wire [0:0] wrote;                           // 上沿实际接受写入
	wire [0:0] read_word;                       // 上沿实际接受读取

	//-----------------时钟生成-----------------//
	// 半周期为 5 ns。
	always #5 begin
		clk = ~clk;
	end

	//------------------初始化------------------//
	// 在下降沿驱动请求，上升沿后等待寄存器更新，再检查本拍结果。
	initial begin
		clk = 0;
		rst = 1;
		rd_en = 0;
		wr_en = 0;
		wr_data = 0;
		repeat(5) @(negedge clk);
		rst = 0;
		repeat(3) @(negedge clk);
		if(empty !== 1'b1 || full !== 1'b0)$fatal(1, "reset flags");
		// 写入 512 个可按序号重建的字，覆盖高位与低位。
		wr_en = 1;
		for(index = 0; index < 512; index = index + 1)begin
			wr_data = 32'hA50F1357 ^ (index * 32'h01020409);
			@(posedge clk);
			#1;
			if(wrote !== 1'b1)$fatal(1, "write rejected at %0d", index);
			@(negedge clk);
		end
		// 保持写请求再送一个哨兵值；稍后的首字比较能发现越界覆盖。
		if(full !== 1'b1)$fatal(1, "not full after 512 writes");
		wr_data = 32'hDEADBEEF;
		@(posedge clk);
		#1;
		if(wrote !== 1'b0)$fatal(1, "overflow write accepted");
		@(negedge clk);
		wr_en = 0;
		// 连续读回，每次同时核对接受标志和该地址原先写入的数据。
		rd_en = 1;
		for(index = 0; index < 512; index = index + 1)begin
			@(posedge clk);
			#1;
			if(read_word !== 1'b1 || rd_data !== (32'hA50F1357
			^ (index * 32'h01020409)))$fatal(1, "read mismatch at %0d: %h", index, rd_data);
			@(negedge clk);
		end
		// 最后一字读出后仍保持请求一拍，检查空读不会成为有效事务。
		if(empty !== 1'b1)$fatal(1, "not empty after 512 reads");
		@(posedge clk);
		#1;
		if(read_word !== 1'b0)$fatal(1, "underflow read accepted");
		$display("PASS FIFO: 512 writes, 512 ordered reads, overflow and underflow rejected");
		$finish;
	end

	//----------------模块实例化----------------//
	// 提供厂商功能模型引用的全局复位层次。
	GTP_GRS GRS_INST(
		.GRS_N(1'b1)
	);

	// 实例化与综合工程相同的 FIFO 封装。
	fifo_capture dut(
		.i_clk(clk),
		.i_rst(rst),
		.i_wr_en(wr_en),
		.i_wr_data(wr_data),
		.i_rd_en(rd_en),
		.o_rd_data(rd_data),
		.o_full(full),
		.o_empty(empty),
		.o_write_accepted(wrote),
		.o_read_accepted(read_word)
	);
endmodule

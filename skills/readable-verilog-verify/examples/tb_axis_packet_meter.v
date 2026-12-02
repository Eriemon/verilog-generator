`timescale 1ns/1ns

/////////////////////////////////////English//////////////////////////////////////
// Company:
// Engineer:
// Create Date:
// Design Name:
// Module Name: tb_axis_packet_meter
// Description: Check packet and byte counts after accepted AXI-Stream beats, stalls, clears and saturation.
// Simulations:
// Referrences:
// Dependencies: axis_packet_meter
// Version:
// Revision Date:
// History:
// Time             Version     Revised by        Contents
/////////////////////////////////////Chinese//////////////////////////////////////
// 版权归属:
// 开发人员:
// 创建日期:
// 设计名称:
// 模块名称: tb_axis_packet_meter
// 模块说明: 检查握手、停顿、清零及饱和时的包数和字节数。
// 仿真工程:
// 参考资料:
// 依赖文件: axis_packet_meter
// 当前版本:
// 修订日期:
// 修订历史:
// 时间             版本        修订人            修订内容
module tb_axis_packet_meter;
    reg clk, rst_n, valid, ready, last, clear;
    reg [3:0] keep;
    wire [31:0] packets, bytes_seen;
    integer checks, failures;

    axis_packet_meter dut (
        .i_axis_aclk(clk), .i_axis_arstn(rst_n), .i_axis_tvalid(valid),
        .i_axis_tready(ready), .i_axis_tlast(last), .i_axis_tkeep(keep),
        .i_clear(clear), .o_packet_count(packets), .o_byte_count(bytes_seen)
    );

    always #5 clk = ~clk;

    task check_outputs;
        input [31:0] expected_packets, expected_bytes;
        begin
            checks = checks + 1;
            if (packets !== expected_packets || bytes_seen !== expected_bytes) begin
                failures = failures + 1;
                $display("METER_FAIL sample=%0d expected=(%h,%h) actual=(%h,%h)",
                         checks, expected_packets, expected_bytes, packets, bytes_seen);
            end
        end
    endtask

    task tick;
        input v, r, l, c;
        input [3:0] k;
        input [31:0] expected_packets, expected_bytes;
        begin
            @(negedge clk);
            valid = v; ready = r; last = l; clear = c; keep = k;
            @(posedge clk);
            #1 check_outputs(expected_packets, expected_bytes);
        end
    endtask

    initial begin
        clk = 0; rst_n = 1; valid = 0; ready = 0; last = 0; clear = 0; keep = 0;
        checks = 0; failures = 0;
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
        if (failures == 0) $display("METER_PASS checks=%0d", checks);
        else $display("METER_FAIL total=%0d", failures);
        $finish;
    end
endmodule

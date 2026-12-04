# XPM_FIFO_SYNC · 单时钟 FWFT 队列和反压

**适用目标**　xilinx / Zynq UltraScale+ MPSoC。深度 32、每字 8 位、FWFT。该宏的读写都在 wr_clk 下进行。empty 撤销且读侧复位忙结束后，dout 才可作为队首。

## 用途

在同一时钟域内吸收上下游短时吞吐差异。适合需要用 ready/valid 连接消费者的队列，本例使用首字预显，让消费者在接受沿前看到队首数据。

## 参数与连接

din、dout 各 8 位。

```verilog
module xpm_fifo_sync_example(
    input wire clk,
    input wire reset,
    input wire in_valid,
    input wire [7:0] in_byte,
    input wire out_ready,
    output wire full,
    output wire empty,
    output wire wr_busy,
    output wire rd_busy,
    output wire [7:0] out_byte
);

    // din、dout 各 8 位。
    xpm_fifo_sync #(
        .FIFO_WRITE_DEPTH(32),  // 参数，可配置写深度为 32 字。
        .WRITE_DATA_WIDTH(8),   // 参数，写入一个字节。
        .READ_DATA_WIDTH(8),    // 参数，读出一个字节。
        .READ_MODE("fwft"),     // 参数，预先展示首字。
        .FIFO_READ_LATENCY(0)   // 参数，FWFT 对应的输出延迟设置。
    )u_core(
        .wr_clk(clk),                             // 1 位，单一时钟，读写共用。
        .rst(reset),                              // 1 位，按写时钟复位，busy 期间屏蔽访问。
        .wr_en(in_valid && !full && !wr_busy),    // 1 位，仅接收实际可写的数据。
        .din(in_byte),                            // 8 位，8 位输入，写沿取样。
        .full(full),                              // 1 位，满标志，禁止继续写。
        .wr_rst_busy(wr_busy),                    // 1 位，写侧复位操作在途。
        .rd_en(out_ready && !empty && !rd_busy),  // 1 位，下游能接收时消费队首。
        .dout(out_byte),                          // 8 位，在非空且复位完成时有效。
        .empty(empty),                            // 1 位，高时没有可消费的首字。
        .rd_rst_busy(rd_busy),                    // 1 位，读侧复位操作在途。
        .sleep(1'b0),                             // 1 位，正常工作，禁止休眠。
        .injectsbiterr(1'b0),                     // 1 位，未启用 ECC 注错。
        .injectdbiterr(1'b0)                      // 1 位，未启用双错注入。
    );
endmodule
```

## 采样与边界

用户 out_valid=!empty && !rd_busy；即使输入已成功写入，也须等输出 out_valid。下游暂停期间 rd_en 必须为零。

## 输入与预期

![本例时序](xpm_fifo_sync-timing.svg)

[WaveDrom 源文件](xpm_fifo_sync-timing.json)

队列已有 A5、3C。观察连续读沿之前的 FWFT 队首，最后一个有效字在第三沿消费。

写入 11、22，等 out_valid 后连续三拍保持 out_ready=0，out_byte 应为 11。随后接受两笔，依次取 11、22；下一次呈现的数据须再由 out_valid 判定。

[AMD 7 系列 XPM 库](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/Xilinx-Parameterized-Macros) · [AMD Versal AI Core XPM 库](https://docs.amd.com/r/en-US/ug1353-versal-architecture-ai-libraries/Xilinx-Parameterized-Macros) · [宏参数与端口](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries/XPM_FIFO_SYNC)

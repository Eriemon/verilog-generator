# FIFO18E1 · 7 系列 18 Kb 硬 FIFO 的同步读

**适用目标**　xilinx / Zynq-7000。例子为共同时钟的普通读模式，每字 9 位（8 位数据和 1 位 parity）。用户只消费普通数据，parity 恒写 0。

## 用途

用 7 Series 的专用 FIFO 按写入顺序交付字节，空满标志用于阻止下溢和上溢。适合上下游访问节奏有短时差异、而消费者只需要队首数据的通路。

## 参数与连接

同一 clk 驱动两个时钟口，DO_REG=0 省去额外寄存级。

```verilog
module fifo18e1_example(
    input wire clk,
    input wire reset,
    input wire [7:0] wr_data,
    input wire push,
    input wire pop,
    output wire full,
    output wire empty,
    output wire write_error,
    output wire read_error,
    output wire [7:0] rd_data
);
    wire [31:0] q_bus;

    // 同一 clk 驱动两个时钟口，DO_REG=0 省去额外寄存级。
    FIFO18E1 #(
        .DATA_WIDTH(9),                     // 参数，每字为 8 数据位和 1 parity 位。
        .FIFO_MODE("FIFO18"),               // 参数，18 Kb 常规端口，未使用 36 位扩宽模式。
        .EN_SYN("TRUE"),                    // 参数，RDCLK 和 WRCLK 连接同一时钟。
        .DO_REG(0),                         // 参数，本例同步模式不加额外输出寄存级；双时钟配置不能沿用此值。
        .FIRST_WORD_FALL_THROUGH("FALSE")   // 参数，普通读模式，先读请求再取数据。
    )u_core(
        .WRCLK(clk),            // 1 位，同步写时钟。
        .RDCLK(clk),            // 1 位，读时钟连接相同网络。
        .RST(reset),            // 1 位，高有效 FIFO 复位，按手册满足脉宽和释放时序。
        .RSTREG(1'b0),          // 1 位，未启用额外输出寄存器复位。
        .REGCE(1'b1),           // 1 位，输出级时钟使能固定有效。
        .DI({24'b0, wr_data}),  // 32 位，32 位物理口，使用低 8 位。
        .DIP(4'b0000),          // 4 位，用户不存储 parity 数据。
        .WREN(push && !full),   // 1 位，仅在未满时接收。
        .RDEN(pop && !empty),   // 1 位，只读取存在的队首。
        .DO(q_bus),             // 32 位，32 位普通输出，本例检查低 8 位。
        .DOP(),                 // 4 位，不消费 parity，输出留空。
        .EMPTY(empty),          // 1 位，空时停止弹出。
        .FULL(full),            // 1 位，满时阻止写入。
        .WRERR(write_error),    // 1 位，诊断满写，应保持无错误。
        .RDERR(read_error)      // 1 位，诊断空读，应保持无错误。
    );
    assign rd_data = q_bus[7:0];
endmodule
```

## 采样与边界

复位时不给 WREN/RDEN，按手册在时钟运行时完成复位序列。不同钟请改用 EN_SYN=FALSE，按原语限制启用输出寄存器并重新确定读返回拍。

## 输入与预期

![本例时序](fifo18e1-timing.svg)

[WaveDrom 源文件](fifo18e1-timing.json)

写入 A5、3C 后等非空，再发两个读请求。列为有效事件，跨时钟的等待间隔省略；读值在各自返回有效时观察。

先分别写 12 和 A7，等 EMPTY=0；拉 RDEN 两个合法读沿，沿后依次观察 q_bus[7:0]。停止请求后确认队列空、没有多交付。

[AMD UG953 · FIFO18E1](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/FIFO18E1)

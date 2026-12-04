# XPM_FIFO_ASYNC：标准读和 FWFT 的消费拍

**适用目标**　xilinx / Versal AI Core / fifo。`XPM_FIFO_ASYNC` 宏由 Vivado 映射；声明读延迟和复位期间的禁止操作。

示例采用 Vivado 的 XPM 异步 FIFO，8 位、深度 32，写读钟独立。先选标准读或首字预显，再设计读侧 valid；这个决定影响消费者在哪一拍可以锁存 dout。

## 用途

通过 Vivado XPM 建立跨时钟域队列，适合将连续采样字交给另一时钟域，并允许下游短时反压。本例用首字预显把已到达的队首呈现给消费者。

## 端口与参数

| 端口或参数 | 使用域 | 实现约定 |
|---|---|---|
| wr_clk、wr_en、din、full | 写域 | wr_en 在写沿生效，full 高时不得写 |
| rd_clk、rd_en、dout、empty | 读域 | 仅在 empty=0 发起合法读 |
| rst、wr_rst_busy、rd_rst_busy | 复位/各自域 | rst 按宏手册在写域处理；忙期间不接受对应域请求 |
| READ_MODE、FIFO_READ_LATENCY | 配置 | std 模式与所选延迟相配；fwft 取 0 |
| WRITE_DATA_WIDTH、READ_DATA_WIDTH、FIFO_WRITE_DEPTH | 配置 | 本例 8、8、32 |
| data_valid | 读域可选标志 | 若使用该端口，按版本开启 USE_ADV_FEATURES 相应位 |

## 接线与时序

FWFT 方案在队首有效且下游 ready 时同时取走 dout 并拉 rd_en。std 方案在同一条件请求，按配置延时或已启用的 data_valid 收数；要预留下游槽位。

```verilog
module xpm_fifo_async_example(
    input wire wclk,
    input wire rclk,
    input wire reset,
    input wire out_ready,
    input wire in_valid,
    input wire [7:0] in_data,
    output wire in_ready,
    output wire out_valid,
    output wire [7:0] out_data
);
    wire rd_rst_busy;
    wire empty;
    wire rd_en;
    wire [7:0] dout;
    wire wr_rst_busy;
    wire full;
    wire wr_en;

    // 以 FWFT 配置连接下游 ready/valid。
    assign out_valid = !rd_rst_busy && !empty;
    assign rd_en = out_valid && out_ready;
    assign out_data = dout;
    assign in_ready = !wr_rst_busy && !full;
    assign wr_en = in_valid && in_ready;

    // FWFT：empty 撤销后可直接观察队首，消费沿给 rd_en。
    xpm_fifo_async #(
        .CDC_SYNC_STAGES(3),      // 参数，指针跨域同步三级，标志存在相应延迟。
        .FIFO_WRITE_DEPTH(32),    // 参数，写侧配置容量 32 字。
        .WRITE_DATA_WIDTH(8),     // 参数，输入按字节接收。
        .READ_DATA_WIDTH(8),      // 参数，等宽读出，每次消费 1 字节。
        .READ_MODE("fwft"),       // 参数，队首预显，便于连接 ready/valid。
        .FIFO_READ_LATENCY(0)     // 参数，与 FWFT 模式配套的配置值。
    )u_queue(
        .wr_clk(wclk),            // 1 位，写域时钟。
        .rd_clk(rclk),            // 1 位，独立读域时钟。
        .rst(reset),              // 1 位，按 wr_clk 域要求复位，期间两侧禁访。
        .wr_en(wr_en),            // 1 位，源有效且写端可用才拉高。
        .din(in_data),            // 8 位，写域的 8 位字节。
        .full(full),              // 1 位，高时写侧反压。
        .wr_rst_busy(wr_rst_busy), // 1 位，写侧忙时不得发写请求。
        .rd_en(rd_en),            // 1 位，消费者接受当前队首的读沿。
        .dout(dout),              // 8 位，非空且不忙时可用的 8 位队首。
        .empty(empty),            // 1 位，高时读端没有有效数据。
        .rd_rst_busy(rd_rst_busy), // 1 位，读侧复位未完成时屏蔽 valid。
        .sleep(1'b0),             // 1 位，常开，不进入休眠。
        .injectsbiterr(1'b0),     // 1 位，未启用单比特 ECC 注错。
        .injectdbiterr(1'b0)      // 1 位，未启用双比特 ECC 注错。
    );
endmodule
```

## 输入与预期

![本例时序](xpm_fifo_async-timing.svg)

[WaveDrom 源文件](xpm_fifo_async-timing.json)

队列已有 A5、3C。观察连续读沿之前的 FWFT 队首，最后一个有效字在第三沿消费。

先等两个 busy 实际撤销，连续写 A1、B2，令 out_ready=0，待 out_valid 后队首应稳定为 A1；一个 ready 沿只取 A1，随后取 B2。跨域标志允许延迟；测试频率比 3:5 并在队列部分占用时复位，确认恢复后只交付新数据。

[AMD XPM_FIFO_ASYNC 参数及使用要求](https://docs.amd.com/r/en-US/ug1353-versal-architecture-ai-libraries/XPM_FIFO_ASYNC)

### 本系列依据

- [UG1353 库与异步 FIFO](https://docs.amd.com/r/en-US/ug1353-versal-architecture-ai-libraries/XPM_FIFO_ASYNC)
- [AMD 器件资源分类](https://docs.amd.com/r/2025.1-English/ug909-vivado-partial-reconfiguration/Design-Elements-Inside-Reconfigurable-Modules)

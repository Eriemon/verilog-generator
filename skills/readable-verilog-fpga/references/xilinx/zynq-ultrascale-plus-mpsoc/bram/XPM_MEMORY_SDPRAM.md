# XPM_MEMORY_SDPRAM · 256×16 简单双口 RAM 与局部写

**适用目标**　xilinx / Zynq UltraScale+ MPSoC。单时钟，A 端写、B 端读，按地址选择 256 个 16 位字。例子在 B 端读到 A 端同址写时选择旧数据。

## 用途

用 Vivado XPM 生成一个写端口和一个独立读端口的存储器。适合一侧持续更新、另一侧按地址查阅的数据表，宏参数可直接约定位宽、写粒度和读延迟。

## 参数与连接

本例精确容量为 256×16=4096 bit。

```verilog
module xpm_memory_sdpram_example(
    input wire clk,
    input wire wr_enable,
    input wire [1:0] byte_we,
    input wire [7:0] wr_addr,
    input wire [15:0] wr_word,
    input wire rd_enable,
    input wire [7:0] rd_addr,
    output wire [15:0] rd_word
);

    // 本例精确容量为 256×16=4096 bit。
    xpm_memory_sdpram #(
        .MEMORY_SIZE(4096),              // 参数，总位数，不是深度。
        .MEMORY_PRIMITIVE("block"),      // 参数，请求映射为块 RAM。
        .CLOCKING_MODE("common_clock"),  // 参数，A/B 同属 clka 时钟域。
        .WRITE_DATA_WIDTH_A(16),         // 参数，写入 16 位字。
        .BYTE_WRITE_WIDTH_A(8),          // 参数，每 8 位一条写使能。
        .READ_DATA_WIDTH_B(16),          // 参数，读出同宽 16 位。
        .ADDR_WIDTH_A(8),                // 参数，8 位写字地址。
        .ADDR_WIDTH_B(8),                // 参数，8 位读字地址。
        .READ_LATENCY_B(1),              // 参数，一次 B 端读采样后观察输出。
        .WRITE_MODE_B("read_first")      // 参数，同钟同址时读出原有内容。
    )u_core(
        .clka(clk),             // 1 位，共用的访问时钟。
        .ena(wr_enable),        // 1 位，允许 A 口访问。
        .wea(byte_we),          // 2 位，2 位字节写使能，bit0 写低字节。
        .addra(wr_addr),        // 8 位，8 位写字地址。
        .dina(wr_word),         // 16 位，16 位写数据。
        .clkb(clk),             // 1 位，本例两端接相同的时钟。
        .enb(rd_enable),        // 1 位，高时 B 口接受读地址。
        .addrb(rd_addr),        // 8 位，8 位读字地址。
        .doutb(rd_word),        // 16 位，16 位同步读结果。
        .regceb(1'b1),          // 1 位，输出寄存时钟使能固定有效。
        .rstb(1'b0),            // 1 位，不请求 B 读输出复位。
        .sleep(1'b0),           // 1 位，保持工作状态。
        .injectsbiterra(1'b0),  // 1 位，不注入单比特 ECC 错。
        .injectdbiterra(1'b0)   // 1 位，不注入双比特 ECC 错。
    );
endmodule
```

## 采样与边界

对 enb 产生对应延迟的业务 valid；不要用当前 addrb 解释上一拍的 doutb。初始化或输出复位与清除 RAM 阵列分开。

## 输入与预期

![本例时序](xpm_memory_sdpram-timing.svg)

[WaveDrom 源文件](xpm_memory_sdpram-timing.json)

共钟读写，先写地址 0、1，再在不写同址时读回。读结果在有效读沿后观察。

先全写地址 3=16’hA53C，再在同一沿 B 读地址 3、A 用 byte_we=01 写入 16’h00E7；该读应见 A53C，后一有效读见 A5E7。另写地址 4 验证无别名。

[AMD 7 系列 XPM 库](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/Xilinx-Parameterized-Macros) · [AMD Versal AI Core XPM 库](https://docs.amd.com/r/en-US/ug1353-versal-architecture-ai-libraries/Xilinx-Parameterized-Macros) · [宏参数与端口](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries/XPM_MEMORY_SDPRAM)

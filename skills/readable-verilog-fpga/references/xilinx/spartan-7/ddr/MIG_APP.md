# MIG 原生用户口：一拍写数据与命令分别握手

**适用目标**　xilinx / Spartan-7 / ddr。PL 外部 DRAM 用匹配 part 与引脚的 MIG 配置；Zynq 的 PS DDR 通过 PS 系统接口访问。

面向配置了 native app 接口的 7 Series MIG。示例假设一次写突发在 UI 侧只有一个数据 beat；多 beat 配置只在最后一个数据 beat 拉高 app_wdf_end。所有判定在 ui_clk 域进行。

## 用途

把业务侧的一次写请求交给 MIG 原生用户接口。适合命令通道和写数据通道可能在不同时钟沿就绪的情况，需要缓存地址与载荷并分别完成握手。

## 端口与参数

| formal | 方向（对 MIG） | 条件 |
|---|---|---|
| ui_clk、ui_clk_sync_rst | 出，各 1 | 以 UI 时钟驱动客户逻辑，复位有效时清待发状态 |
| init_calib_complete | 出 1 | 本例等校准完成才发请求 |
| app_addr、app_cmd | 入，宽度见配置、3 | 写命令 000，读命令 001；地址粒度按该配置的 UI 地址映射 |
| app_en、app_rdy | 入/出，各 1 | 命令接受条件是两者同高的 UI 上升沿 |
| app_wdf_wren、app_wdf_rdy | 入/出，各 1 | 写数据另行握手 |
| app_wdf_data、app_wdf_mask、app_wdf_end | 入 | mask 每字节 1 位，高表示屏蔽；end 标记本突发末 beat |
| app_rd_data、app_rd_data_valid、app_rd_data_end | 出 | 仅在 valid 高时接收返回，用户必须能接收该拍 |

## 接线与时序

最小单事务控制器可先交付写数据，数据握手后才发匹配命令，遵守 MIG 对命令领先数据的最大间隔。两条通道各自保存 pending 位，等待时保持本通道的所有字段，已握手的一侧不能重复发送。

```verilog
module mig_app_example(
    input wire ui_clk,
    input wire reset,
    input wire app_rdy,
    input wire app_wdf_rdy,
    input wire start,
    input wire [27:0] addr,
    input wire [127:0] data,
    input wire init_calib_complete,
    output reg app_en,
    output reg app_wdf_wren,
    output wire app_wdf_end,
    output wire [2:0] app_cmd,
    output reg [27:0] app_addr,
    output reg [127:0] app_wdf_data,
    output wire [15:0] app_wdf_mask,
    output wire ready
);

    assign app_cmd = 3'b000;
    assign app_wdf_mask = 16'b0;
    assign app_wdf_end = app_wdf_wren;
    assign ready = init_calib_complete && !app_en && !app_wdf_wren && !reset;

    // 锁存一个已对齐的请求，直至数据与命令均在 UI 时钟域获接收。
    always @(posedge ui_clk) begin
        if (ready && start) app_addr <= addr;
    end

    always @(posedge ui_clk) begin
        if (ready && start) app_wdf_data <= data;
    end

    // 一个突发恰好一个 UI beat。先送数据，只有数据握手后才置命令有效。
    always @(posedge ui_clk) begin
        if (reset) app_wdf_wren <= 1'b0;
        else if (ready && start) app_wdf_wren <= 1'b1;
        else if (app_wdf_rdy) app_wdf_wren <= 1'b0;
    end

    always @(posedge ui_clk) begin
        if (reset) app_en <= 1'b0;
        else if (app_wdf_wren && app_wdf_rdy) app_en <= 1'b1;
        else if (app_rdy) app_en <= 1'b0;
    end
endmodule
```

## 输入与预期

![本例时序](mig_app-timing.svg)

[WaveDrom 源文件](mig_app-timing.json)

请求已经锁存，沿前观察两个独立通道。写数据先于写命令被接受。

校准完成后令 app_wdf_rdy 连续 0、0、1，数据只能入队一次。接着拉高 app_en，令 app_rdy=0、1，保持地址直到命令被收。向合法对齐地址写两种不同图样，再读回并核对完整字节及 mask 屏蔽的字节。校准通过、功能仿真和板上读回分别记录。

[AMD MIG 用户口](https://docs.amd.com/r/en-US/mig/User-Interface)

### 本系列依据

- [UG953 器件库](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries)
- [MIG 用户接口](https://docs.amd.com/r/en-US/mig/User-Interface)

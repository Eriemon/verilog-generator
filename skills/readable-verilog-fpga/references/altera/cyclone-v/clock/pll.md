# PLL/CCC 与复位：输出时钟何时可以放行

**适用目标**　altera / Cyclone V / clock。使用该系列 PLL IP 输出时钟与 SDC，核对 compensated clock 和复位。 下例为接口设计或推断接法，是否能映射取决于该料号和配置。

根据器件给定的输入分频、反馈倍频、输出分频范围，在 IP 配置器内选合法组合。示例仅用于核算：输入 50 MHz、输入除 1、反馈乘 16 得 800 MHz VCO，输出除 8 得 100 MHz；实际器件须另外满足 VCO、PFD 与输出范围。

## 用途

在 PLL 锁定后按输出时钟同步释放业务逻辑复位。适合系统上电或重新锁定后的启动控制；本页示例负责复位放行，时钟由工程中的 PLL 提供。

## 端口与参数

| 角色 | 域/方向 | 使用方法 |
|---|---|---|
| ref_clk | 专用输入 | 写入输入周期约束，按封装确认时钟能力 |
| clk_out | 专用输出 | 使用全局/区域网络，生成时钟约束与反馈方案匹配 |
| locked | 输出 1 位 | 表示配置规定的锁定条件，作为复位控制条件输入 |
| release_pipe | 目的域示例 2 位 | 失锁时断言复位，锁定后按目的时钟同步释放 |
| feedback | 模式相关 | 内部或外部补偿按模板闭环，错误反馈可能表面有钟而相位不对 |

## 接线与时序

不要用普通组合 AND 直接门控时钟。以下为允许异步断言的一个复位域示例；若下游核要求复位保持若干周期或等待额外 ready，应在此基础上计数。对 locked 毛刺有要求时先按厂商的失锁滤波约定处理。

```verilog
module pll_example(
    input wire board_reset_n,
    input wire pll_locked,
    input wire clk_out,
    output wire domain_reset_n
);

    // 锁定以后，仅在新时钟的有效沿逐级释放本域复位。
    wire reset_async_n = board_reset_n && pll_locked;
    reg [1:0] release_pipe;
    always @(posedge clk_out or negedge reset_async_n) begin
        if (!reset_async_n) release_pipe <= 2'b00;
        else release_pipe <= {release_pipe[0], 1'b1};
    end
    assign domain_reset_n = release_pipe[1];
endmodule
```

## 输入与预期

![本例时序](pll-timing.svg)

[WaveDrom 源文件](pll-timing.json)

锁定与板级复位均已满足后，两个输出域上升沿依次移入 1。

clk_out 停止时撤销 locked，应能立即进入复位。重新锁定并在第一个有效沿前满足恢复时间，前两拍 release_pipe 依次为 01、11。周期实测应为约 10 ns；时序报告要能从输入约束追到真实 generated clock。

[Spartan-6 Clocking Resources](https://docs.amd.com/api/khub/documents/uZmELOYPcEuAutWXD8u6FA/content) · [H7 时钟资源及 PLL 指南](https://www.hercules-micro.com/index/index/core?id=16)

### 本系列依据

- [Cyclone V 嵌入存储](https://docs.altera.com/r/docs/683375/current/cyclone-v-device-handbook-volume-1-device-interfaces-and-integration/embedded-memory-features)
- [Cyclone V 器件手册](https://community.altera.com/t5/s/jgyke29768/attachments/jgyke29768/fpga-device/81205/1/cyclone5_handbook.pdf)
- [Cyclone V GX/GT/SX/ST 收发器表](https://docs.altera.com/r/docs/683801/current/cyclone-v-device-datasheet/transceiver-specifications-for-cyclone-v-gx-gt-sx-and-st-devices)

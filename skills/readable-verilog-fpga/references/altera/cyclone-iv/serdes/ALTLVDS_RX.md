# ALTLVDS_RX · 单 lane LVDS 接收接口

**适用目标**　altera / Cyclone IV。以 Quartus 生成的单 lane、因子 8 的 LVDS 核为例。外部 PLL、数据对齐等选项会改变生成端口，例子只展示启用对应功能时的接口。

## 用途

从 LVDS 串行输入恢复并行数据字，交给较低速的字时钟域处理。适合在 Quartus 中为接收 lane 配置固定解串比，并按训练字调整边界的设计。

## 参数与连接

将 Quartus 接收 IP 命名为 lvds_rx_1x8，选 1 lane、1:8、内部 PLL，启用通道对齐输入与字时钟输出。将生成 IP 与本模块一同编译。

```verilog
module altlvds_rx_example(
    input wire serial_in,
    input wire refclk,
    input wire align_req,
    output wire [7:0] rx_word,
    output wire word_clk
);

    lvds_rx_1x8 u_rx(
        .rx_in(serial_in),  // 1 位，一条 LVDS lane 的接收输入。
        .rx_inclock(refclk),  // 1 位，本例使用内置 PLL 的输入参考钟。
        .rx_out(rx_word),  // 8 位，宽度等于通道数乘以解串因子。
        .rx_outclock(word_clk),  // 1 位，并行字域时钟。
        .rx_channel_data_align(align_req)  // 1 位，仅在启用数据对齐端口的配置使用。
    );
endmodule
```

## 采样与边界

读并行字使用 rx_outclock 域；发数据对齐请求后等待手册给定的恢复字钟数再检查字，不能同拍比较。

## 输入与预期

![本例时序](altlvds_rx-timing.svg)

[WaveDrom 源文件](altlvds_rx-timing.json)

字界已对齐。先传全零字，再传全一字，每格是一个串行位槽；字装载至线路的流水延迟未画入。

在已知帧界交替发送 8’h53、8’hA6，期望接收配置解释后的字连续交替。若固定旋转一位，检查 bitslip 和帧界；每字前后半段都错误时检查 PLL 相位、对齐极性和 lane 位序。

[Altera ALTLVDS_RX 接口](https://docs.altera.com/r/docs/683062/17.1/lvds-serdes-transmitter/receiver-ip-cores-user-guide/altlvds_rx-ports) · [ALTLVDS 配置参数](https://docs.altera.com/r/docs/683062/17.1/lvds-serdes-transmitter/receiver-ip-cores-user-guide/command-line-interface-parameters)

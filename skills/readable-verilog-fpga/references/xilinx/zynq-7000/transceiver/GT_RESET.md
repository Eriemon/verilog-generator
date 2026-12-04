# GT Wizard：从参考时钟到第一字有效

**适用目标**　xilinx / Zynq-7000 / transceiver。SelectIO 用 `ISERDESE2`/`OSERDESE2`。GT 另查型号：Artix-7 查 GTP，Kintex-7 查 GTX；Spartan-7 无硬 GT。

以 7 Series GTX/GTH Wizard（PG168）为例，复位完成只意味着通道能工作，接收字对齐/协议训练仍须由所选模式提供。超高速通道的 DRP 时钟、恢复时钟和业务时钟可能相互异步。

## 用途

将 GT Wizard 的接收复位完成状态与字对齐状态结合，控制业务逻辑从哪一拍起统计有效字。适合链路重新锁定后需要丢弃未对齐数据的接收端。

## 端口与参数

| 信号 | 方向/域 | 如何使用 |
|---|---|---|
| GTREFCLK | 专用时钟输入 | 由合法的 MGT 差分参考管脚/缓冲进入 common 或 channel |
| TXUSRCLK2、RXUSRCLK2 | 用户并行接口时钟 | 用示例时钟网络产生，按线速和内部数据宽度选定 |
| TXRESETDONE、RXRESETDONE | 原语输出 | 在对应用户域确认；Wizard 示例有 gt_txresetdone_out 等包装输出 |
| RXBYTEISALIGNED | 8b/10b 对齐配置的状态 | 在启用相应字节对齐功能时判定字边界 |
| TXDATA、RXDATA | 各自用户域并行数据 | K 字符、控制位及有效数据按生成模式映射 |

## 接线与时序

按生成的 example design 保留复位控制、共享 PLL 及用户时钟网络。控制域可检测复位完成和锁丢失，接收字计数器必须在 RXUSRCLK2 域运行。若使用原始 PMA 模式，无 RXBYTEISALIGNED 语义，应由自定义训练序列定义对齐成功。

```verilog
module gt_reset_example(
    input wire rxusrclk2,
    input wire reset_done_rx,
    input wire aligned_rx,
    input wire payload_valid,
    output reg [31:0] good_words
);

    // 此处 reset_done_rx、aligned_rx 均已位于接收用户时钟域。
    always @(posedge rxusrclk2) begin
        if (!reset_done_rx || !aligned_rx) good_words <= 0;
        else if (payload_valid) good_words <= good_words + 1'b1;
    end
endmodule
```

## 输入与预期

![本例时序](gt_reset-timing.svg)

[WaveDrom 源文件](gt_reset-timing.json)

本地复位已释放。失去字对齐时清计数，对齐后只在有效沿累加。

先只运行 refclk 和复位序列；RESETDONE 之前不接收数据。训练字完成后发送 0x12、34、A7 等不对称字，核对位序与数据宽度。丢参考时钟后屏蔽 valid 并重训；在带硬件的工程里记录眼图、BER 和锁定状态，行为级仿真只能证明状态机/接口。

[AMD PG168 Wizard 端口](https://docs.amd.com/r/en-US/gtwizard/Port-Descriptions)

### 本系列依据

- [UG953 器件库](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries)
- [MIG 用户接口](https://docs.amd.com/r/en-US/mig/User-Interface)

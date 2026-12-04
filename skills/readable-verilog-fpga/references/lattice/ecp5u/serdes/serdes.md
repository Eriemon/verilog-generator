# ECP5U 源同步接收的首个有效字

**适用目标**　lattice / ECP5U / serdes。下例是源同步接口在字时钟域的有效字计数；双沿采样可对照 [IDDRX1F](../ddio/IDDRX1F.md)。LFE5U 没有 DCU；下表的硬收发器一列仅用于与 UM/UM5G 选型对照。

源同步接口有发送端转发的时钟；高速收发器的 RX 通常由 CDR 恢复时钟。先选数据路径，再定义每个字的位序、对齐边界和训练结束条件。下列是包装信号，具体 formal 以该系列模型为准。

## 用途

在接收字时钟域判定哪些字可以计入有效载荷。适合调试训练或重启后的首字问题：本页用接口就绪、字锁定和有效标志控制计数，具体收发通道由系列对应的 I/O 资源实现。

## 端口与参数

| 信号 | 源同步 I/O | 高速收发器 |
|---|---|---|
| 串行管脚 | 单端或支持该标准的差分对 | 专用 TXP/N、RXP/N 与参考时钟 |
| 并行数据 | N 位/字；双沿模式 f_bitclk=N×f_word/2 | 用户宽度、编码比和 gearbox 决定 usrclk，不能只用线速除以 payload 宽度 |
| 时钟 | 同源 fast_clk、word_clk | refclk、TX/RX 用户时钟、独立复位管理钟 |
| 对齐 | 训练字、bitslip 或固定时序 | PLL/CDR 就绪、通道复位完成、PCS 字/块锁定分别观察 |

## 接线与时序

4:1 双沿例发送并行 0xD（约定 LSB first），四个串行采样点为 1、0、1、1。接收时可以 4 种相位拼出不同字；用已知训练序列定位首位，随后再启用数据 valid。对于 8b/10b 配置应同时检查控制字符和 disparity/编码错误。

```verilog
module serdes_example(
    input wire rx_word_clk,
    input wire rx_reset_done,
    input wire word_locked,
    input wire payload_valid,
    output reg [31:0] words_seen
);

    // 只对已经完成训练的有效用户字计数。
    always @(posedge rx_word_clk) begin
        if (!rx_reset_done || !word_locked) words_seen <= 0;
        else if (payload_valid) words_seen <= words_seen + 1'b1;
    end
endmodule
```

## 输入与预期

![本例时序](serdes-timing.svg)

[WaveDrom 源文件](serdes-timing.json)

本地复位已释放。失去字对齐时清计数，对齐后只在有效沿累加。

重复训练字后发送两个不同字；接收端应按顺序递交一次。主动制造一位错相，验证重对齐期间 valid 屏蔽。移除参考时钟再恢复时，应走用户手册的重训/复位序列。功能模型不能给出真实 CDR 抖动容限或眼图余量。

[AMD GT Wizard 端口](https://docs.amd.com/r/en-US/gtwizard/Port-Descriptions) · [Trion 源同步 I/O](https://www.efinixinc.com/docs/trion-interfaces-ug-v8.5.pdf)

### 本系列依据

- [ECP5 器件资源矩阵](https://www.latticesemi.com/Products/FPGAandCPLD/ECP5)
- [ECP5 存储与 FIFO_DC 指南](https://media.latticesemi.com/-/media/LatticeSemi/Documents/ApplicationNotes/EH/FPGA-TN-02204-1-6-ECP5-and-ECP5-5G-Memory-Usage-Guide.ashx?document_id=50466)
- [GitHub · Yosys ECP5 硬块声明](https://github.com/YosysHQ/yosys/blob/main/techlibs/lattice/cells_bb_ecp5.v)

# IBUFDS / OBUFDS：差分对的方向和位序

**适用目标**　xilinx / Zynq UltraScale+ MPSoC / io。`IDDRE1`/`ODDRE1`，精确延迟用本系列 I/O delay 或 SelectIO Wizard 并验证校准。

7 Series、UltraScale/UltraScale+ 选择当前器件和 bank 支持的单比特差分缓冲。本例接收一路逻辑数据并发送另一路。若是 MGT 专用参考时钟，应选对应专用输入缓冲。

## 用途

把板外一对互补差分信号接收为一个内部逻辑位。适合普通差分数据或源同步接口的输入端，需按板级电气标准选择管脚对和终端。 发送方向由本例的 OBUFDS 将内部逻辑位转换为互补输出。

## 端口与参数

| formal | 方向 | 连接 |
|---|---|---|
| IBUFDS.I、IB | 从管脚输入 | 输入 P、N 各 1 位 |
| IBUFDS.O | 到 fabric | 差分判决后的单比特 |
| OBUFDS.I | 从 fabric 输入 | 待输出位 |
| OBUFDS.O、OB | 到管脚输出 | 分别为正、负输出 |

## 接线与时序

在管脚约束中分别绑定 P/N，按 VCCO、端接和板级标准确定 IOSTANDARD。差分缓冲做电平转换；如果数据与系统钟异步仍需相应的捕获电路。

```verilog
module ibufds_example(
    input wire i_p,
    input wire i_n,
    input wire tx_bit,
    output wire rx_bit,
    output wire o_p,
    output wire o_n
);

    // 收、发为不同管脚对。
    IBUFDS u_input(
        .I(i_p),     // 1 位，接收差分对的正脚。
        .IB(i_n),    // 1 位，接收差分对的负脚。
        .O(rx_bit)   // 1 位，差分判决后的内部数据。
    );
    OBUFDS u_output(
        .I(tx_bit),  // 1 位，输出缓冲待发送的内部数据。
        .O(o_p),     // 1 位，发送差分对的正脚。
        .OB(o_n)     // 1 位，发送差分对的负脚。
    );
endmodule
```

## 输入与预期

![本例时序](ibufds-timing.svg)

[WaveDrom 源文件](ibufds-timing.json)

差分输入互补；接收端取正端逻辑值。

将输入对依次置为 10、01，内部 rx_bit 应为 1、0。输出 tx_bit 从 0 变为 1，管脚对从 01 变为 10。两输入相等时不作为有效测试向量；测试 P/N 反接时数据翻转，可用不对称训练字识别。

[AMD IBUFDS](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/IBUFDS) · [AMD OBUFDS](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries/OBUFDS)

### 本系列依据

- [UG974 器件库](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries)
- [AMD UNISIM RAMB36E2 声明](https://github.com/Xilinx/XilinxUnisimLibrary/blob/master/verilog/src/unisims/RAMB36E2.v)

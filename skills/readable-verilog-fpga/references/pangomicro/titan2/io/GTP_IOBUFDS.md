# GTP_IOBUFDS

**适用目标**　Pango Titan2 / io。

本例使用差分对。在引脚约束中绑定封装焊盘并设置与对端及 bank 电压相符的 I/O 标准。

## 用途

让同一组管脚在发送和接收之间换向，并将管脚实际电平回读到逻辑。适合共享数据线，切换方向时须给双方留出释放时间。

## 完整例化

```verilog
module gtp_iobufds_example(
    output wire o_rx,
    inout wire io_pad_p,
    inout wire io_pad_n,
    input wire i_tx,
    input wire i_release
);

    GTP_IOBUFDS #(
        .IOSTANDARD("DEFAULT")            // 参数，电气标准由本工程的管脚约束确定。
    )u_core(
        .O(o_rx),                         // 1 位，逻辑侧接收焊盘电平。
        .IO(io_pad_p),                    // 1 位，共享焊盘，释放时可由外部驱动。
        .IOB(io_pad_n),                   // 1 位，差分共享焊盘负端。
        .I(i_tx),                         // 1 位，逻辑侧发送数据。
        .T(i_release)                     // 1 位，高电平关闭输出驱动，交还线路。
    );
endmodule
```

## 输入与预期

前两格由 FPGA 发 0、1，后两格释放，由外部驱动 0、1，读取 o_rx。双方须留出换向时间。

![本例时序](gtp_iobufds-timing.svg) · [时序图源文件](gtp_iobufds-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_IOBUFDS.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

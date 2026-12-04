# GTP_INBUFG

**适用目标**　Pango Titan2 / io。

本例使用单端管脚。在引脚约束中绑定封装焊盘并设置与对端及 bank 电压相符的 I/O 标准。

## 用途

将单端板级时钟从时钟输入管脚送入器件。适合外部振荡器提供单根时钟线，并需要接入后续 PLL 或时钟缓冲的设计。

## 完整例化

```verilog
module gtp_inbufg_example(
    output wire o_rx,
    input wire i_pad
);

    GTP_INBUFG #(
        .IOSTANDARD("DEFAULT")            // 参数，电气标准由本工程的管脚约束确定。
    )u_core(
        .O(o_rx),                         // 1 位，逻辑侧接收焊盘电平。
        .I(i_pad)                         // 1 位，板侧接收输入。
    );
endmodule
```

## 输入与预期

驱动稳定的 0、1、0、1，逻辑侧跟随输入。

![本例时序](gtp_inbufg-timing.svg) · [时序图源文件](gtp_inbufg-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_INBUFG.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

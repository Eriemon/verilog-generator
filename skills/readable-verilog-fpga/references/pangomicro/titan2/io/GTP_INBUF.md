# GTP_INBUF

**适用目标**　Pango Titan2 / io。

本例使用单端管脚。在引脚约束中绑定封装焊盘并设置与对端及 bank 电压相符的 I/O 标准。

## 用途

把单端输入管脚的电平送入 FPGA 逻辑。适合需要显式绑定输入缓冲、并按板级电压配置该 I/O bank 的外部状态或数据信号。

## 完整例化

```verilog
module gtp_inbuf_example(
    output wire o_rx,
    input wire i_pad
);

    GTP_INBUF #(
        .IOSTANDARD("DEFAULT")            // 参数，电气标准由本工程的管脚约束确定。
    )u_core(
        .O(o_rx),                         // 1 位，逻辑侧接收焊盘电平。
        .I(i_pad)                         // 1 位，板侧接收输入。
    );
endmodule
```

## 输入与预期

驱动稳定的 0、1、0、1，逻辑侧跟随输入。

![本例时序](gtp_inbuf-timing.svg) · [时序图源文件](gtp_inbuf-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_INBUF.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

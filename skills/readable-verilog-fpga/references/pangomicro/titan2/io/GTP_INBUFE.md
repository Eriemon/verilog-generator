# GTP_INBUFE

**适用目标**　Pango Titan2 / io。

本例使用单端管脚。在引脚约束中绑定封装焊盘并设置与对端及 bank 电压相符的 I/O 标准。

## 用途

接收单端输入，并通过使能控制输入缓冲的工作状态。适合管脚只在特定接收时段使用的接口。

## 完整例化

```verilog
module gtp_inbufe_example(
    output wire o_rx,
    input wire i_pad
);

    GTP_INBUFE #(
        .IOSTANDARD("DEFAULT")            // 参数，电气标准由本工程的管脚约束确定。
    )u_core(
        .O(o_rx),                         // 1 位，逻辑侧接收焊盘电平。
        .EN(1'b1),                        // 1 位，启用输入缓冲。
        .I(i_pad)                         // 1 位，板侧接收输入。
    );
endmodule
```

## 输入与预期

驱动稳定的 0、1、0、1，逻辑侧跟随输入。

![本例时序](gtp_inbufe-timing.svg) · [时序图源文件](gtp_inbufe-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_INBUFE.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

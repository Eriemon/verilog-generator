# GTP_INBUFEDS

**适用目标**　Pango Titan2 / io。

本例使用差分对。在引脚约束中绑定封装焊盘并设置与对端及 bank 电压相符的 I/O 标准。

## 用途

接收差分输入并控制接收缓冲的使能。适合在活动期采样差分对、待机期关闭输入缓冲的接口。

## 完整例化

```verilog
module gtp_inbufeds_example(
    output wire o_rx,
    input wire i_pad_p,
    input wire i_pad_n
);

    GTP_INBUFEDS #(
        .IOSTANDARD("DEFAULT")            // 参数，电气标准由本工程的管脚约束确定。
    )u_core(
        .O(o_rx),                         // 1 位，逻辑侧接收焊盘电平。
        .EN(1'b1),                        // 1 位，启用输入缓冲。
        .I(i_pad_p),                      // 1 位，板侧接收输入。
        .IB(i_pad_n)                      // 1 位，差分接收负端。
    );
endmodule
```

## 输入与预期

驱动稳定的 0、1、0、1，逻辑侧跟随输入。差分测试保持两端互补。

![本例时序](gtp_inbufeds-timing.svg) · [时序图源文件](gtp_inbufeds-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_INBUFEDS.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

# GTP_OUTBUF

**适用目标**　Pango Titan2 / io。

本例使用单端管脚。在引脚约束中绑定封装焊盘并设置与对端及 bank 电压相符的 I/O 标准。

## 用途

将内部逻辑电平持续驱动到单端输出管脚。适合由本设备独占驱动的控制线或数据线。

## 完整例化

```verilog
module gtp_outbuf_example(
    output wire o_pad,
    input wire i_tx
);

    GTP_OUTBUF #(
        .IOSTANDARD("DEFAULT")            // 参数，电气标准由本工程的管脚约束确定。
    )u_core(
        .O(o_pad),                        // 1 位，驱动封装管脚。
        .I(i_tx)                          // 1 位，逻辑侧发送数据。
    );
endmodule
```

## 输入与预期

先驱动 0 和 1。输出每次随输入更新。

![本例时序](gtp_outbuf-timing.svg) · [时序图源文件](gtp_outbuf-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_OUTBUF.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

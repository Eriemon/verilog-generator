# GTP_OUTBUFDS

**适用目标**　Pango Titan2 / io。

本例使用差分对。在引脚约束中绑定封装焊盘并设置与对端及 bank 电压相符的 I/O 标准。

## 用途

将内部的一位发送数据转换为一对互补输出。适合需要持续驱动外部差分接收端的普通 I/O 通路。

## 完整例化

```verilog
module gtp_outbufds_example(
    output wire o_pad_p,
    output wire o_pad_n,
    input wire i_tx
);

    GTP_OUTBUFDS #(
        .IOSTANDARD("DEFAULT")            // 参数，电气标准由本工程的管脚约束确定。
    )u_core(
        .O(o_pad_p),                      // 1 位，驱动封装管脚。
        .OB(o_pad_n),                     // 1 位，差分输出负端，与正端互补。
        .I(i_tx)                          // 1 位，逻辑侧发送数据。
    );
endmodule
```

## 输入与预期

先驱动 0 和 1。输出每次随输入更新。

![本例时序](gtp_outbufds-timing.svg) · [时序图源文件](gtp_outbufds-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_OUTBUFDS.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

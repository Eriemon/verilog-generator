# GTP_OUTBUFTDS

**适用目标**　Pango Titan2 / io。

本例使用差分对。在引脚约束中绑定封装焊盘并设置与对端及 bank 电压相符的 I/O 标准。

## 用途

在发送阶段驱动外部线路，在交接阶段将输出置为高阻。适合需要撤销驱动的共享线路，单端或差分版本取决于板级连接。

## 完整例化

```verilog
module gtp_outbuftds_example(
    output wire o_pad_p,
    output wire o_pad_n,
    input wire i_tx,
    input wire i_release
);

    GTP_OUTBUFTDS #(
        .IOSTANDARD("DEFAULT")            // 参数，电气标准由本工程的管脚约束确定。
    )u_core(
        .O(o_pad_p),                      // 1 位，驱动封装管脚。
        .OB(o_pad_n),                     // 1 位，差分输出负端，与正端互补。
        .I(i_tx),                         // 1 位，逻辑侧发送数据。
        .T(i_release)                     // 1 位，高电平关闭输出驱动，交还线路。
    );
endmodule
```

## 输入与预期

先驱动 0 和 1。后两格拉高 i_release，无外部驱动时焊盘应为 Z。

![本例时序](gtp_outbuftds-timing.svg) · [时序图源文件](gtp_outbuftds-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_OUTBUFTDS.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

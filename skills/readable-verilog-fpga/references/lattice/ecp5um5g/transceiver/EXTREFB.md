# EXTREFB

**适用目标**　lattice/ecp5um5g / transceiver。

ECP5UM/UM5G 的 DCU 专用参考时钟输入。此配置假设交流耦合，板上不再并联第二个 100 Ω 终端。选用 DC 耦合或外部偏置时重新确定参数。

## 用途

将板上的差分参考时钟从专用管脚送到高速收发器的时钟资源。适合为收发器 PLL 提供参考源，选择时需核对目标通道与参考钟管脚的物理连接。

## 完整示例

```verilog
module extrefb_example(
    input wire i_ref_p,
    input wire i_ref_n,
    output wire o_dcu_ref
);

    EXTREFB #(
        .REFCK_PWDNB("0b1"),                // 参数，打开参考时钟缓冲。
        .REFCK_RTERM("0b1"),                // 参数，选择 100 Ω 片内差分终端。
        .REFCK_DCBIAS_EN("0b1")             // 参数，打开片内直流偏置，用于本例交流耦合输入。
    )u_core(
        .REFCLKP(i_ref_p),                  // 1 位，专用参考钟对的正端。
        .REFCLKN(i_ref_n),                  // 1 位，专用参考钟对的负端。
        .REFCLKO(o_dcu_ref)                 // 1 位，送到同一或允许共用参考钟的 DCU。
    );
endmodule
```

## 输入与预期

输入一对互补参考时钟；图示稳态时钟关系。通过 Diamond 布局报告确认所选 DCU 的参考钟可达，再按配置检查 PLL 锁定。

![本例时序](extrefb-timing.svg) · [WaveDrom 源文件](extrefb-timing.json)

[Lattice ECP5/ECP5-5G SerDes/PCS User Guide，EXTREF](https://www.latticesemi.com/api/document/download?id=50463#page=85)

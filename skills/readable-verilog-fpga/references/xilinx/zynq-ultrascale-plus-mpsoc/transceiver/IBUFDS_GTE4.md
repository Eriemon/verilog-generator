# IBUFDS_GTE4

**适用目标**　xilinx/zynq-ultrascale-plus-mpsoc / transceiver。

本例使用 GT 专用参考钟缓冲。先核对具体料号有相应的 PL GT、封装引出了 MGTREFCLK，且该参考钟能到达所选 Quad。Zynq 系列须另外区分 PS 与 PL 资源。

## 用途

将板上的差分参考时钟从专用管脚送到高速收发器的时钟资源。适合为收发器 PLL 提供参考源，选择时需核对目标通道与参考钟管脚的物理连接。

## 完整示例

```verilog
module ibufds_gte4_example(
    input wire i_ref_p,
    input wire i_ref_n,
    output wire o_gt_ref
);

    IBUFDS_GTE4 u_core(
        .I(i_ref_p),                        // 1 位，专用 MGTREFCLK 差分对的正端。
        .IB(i_ref_n),                       // 1 位，差分对负端。
        .CEB(1'b0),                         // 1 位，低有效使能，保持参考钟工作。
        .O(o_gt_ref),                       // 1 位，连接所选 GT 通道或公共 PLL 的参考钟输入。
        .ODIV2()                            // 1 位，本例不将另一路输出送入 fabric。
    );
endmodule
```

## 输入与预期

保持使能，差分参考钟成对反相。图中显示缓冲后稳态逻辑关系，不能由此判定 PLL 已锁定或 RX 已对齐。

![本例时序](ibufds_gte4-timing.svg) · [WaveDrom 源文件](ibufds_gte4-timing.json)

[AMD UG974 · IBUFDS_GTE4](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries/IBUFDS_GTE4)

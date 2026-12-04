# GTP_IODELAY_E2

**适用目标**　Pango Titan2 / iodelay。

DDR 源同步接收中的一个物理数据延迟单元。此例将 tap 固定为 0x10，观察输入边沿经延迟路径传至输出。完整 DDR 通道的 DQS、训练与字节组连接由匹配封装的 HMIC 配置产生。

## 用途

在物理 I/O 数据路径中按 tap 调整边沿的到达时间。适合源同步或 DDR 接收中需要补偿数据与采样时钟偏差的单条信号。

## 完整例化

```verilog
module gtp_iodelay_e2_example(
    output wire o_data,
    input wire i_data
);

    GTP_IODELAY_E2 #(
        .DELAY_STEP_SEL("PARAMETER"),     // 参数，从静态参数取 tap 码。
        .DELAY_STEP_VALUE(8'h10),         // 参数，固定 tap 选择码，合法上限 F7。
        .TDELAY_EN("FALSE")               // 参数，关闭动态控制锁存。
    )u_core(
        .DO(o_data),                      // 1 位，经过所选延迟路径的数据。
        .DI(i_data),                      // 1 位，来自物理 I/O 路径的数据。
        .DELAY_SEL(1'b0),                 // 1 位，选择第 0 条延迟路径。
        .DELAY_STEP(8'b0),                // 8 位，参数方式下端口 tap 码未选用。
        .EN_N(1'b0)                       // 1 位，低有效控制，保持使能。
    );
endmodule
```

## 输入与预期

输入翻转并保持足够长时间后，DO 应同极性跟随 DI。波形定性表示边沿次序，实际延迟量依速度等级、校准和布局而定。

![本例时序](gtp_iodelay_e2-timing.svg) · [时序图源文件](gtp_iodelay_e2-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_IODELAY_E2.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

# GTP_FIFO36K_E1 · 36 Kb FIFO 的 8 位非 ECC 通路

**适用目标**　pangomicro / Logos2。Logos2 与 Titan2 的系列库均在 `common/lib/gtp_lib.v` 中声明了这一单元。DI 与 DO 为 72 位。ECC 注错端口与第一代 Logos 的包重发端口语义不同。

## 用途

在 36 Kbit 硬 FIFO 中积存数据，吸收写端与读端之间的突发流量。适合独立时钟间需要较大片内队列的场合，容量按选定字宽折算。

## 参数与连接

本例关闭 ECC，输入字节按低位对齐，fifo_q 声明为 [71:0]。

```verilog
module gtp_fifo36k_e1_example(
    input wire wclk,
    input wire rclk,
    input wire wr_req,
    input wire rd_req,
    input wire reset,
    input wire [7:0] wr_data,
    output wire full,
    output wire empty,
    output wire [7:0] rd_data
);

    //-----------------内部信号-----------------//
    wire [71:0] fifo_q;                         // 保留原语物理读口的全部位，本例消费低 8 位。
    // 本例关闭 ECC，输入字节按低位对齐，fifo_q 声明为 [71:0]。
    GTP_FIFO36K_E1 #(
        .DATA_WIDTH(8),          // 参数，8 位等宽读写，使用物理数据总线低 8 位。
        .DO_REG(0),              // 参数，关闭附加读输出寄存级，数据仍按读沿同步返回。
        .USE_EMPTY(1),           // 参数，开启 EMPTY，读侧据此禁止空读。
        .USE_FULL(1),            // 参数，开启 FULL，写侧据此禁止满写。
        .SYNC_FIFO("FALSE"),     // 参数，采用双时钟异步模式。
        .ECC_WRITE_EN("FALSE"),  // 参数，8 位配置不生成 ECC。
        .ECC_READ_EN("FALSE")    // 参数，读侧直接交付数据，不启用纠错。
    )u_core(
        .WCLK(wclk),             // 1 位，写域上升沿接收新字。
        .DI({64'b0, wr_data}),   // 72 位，8 位用户字接低位，其余输入固定为 0。
        .WCE(wr_req && !full),   // 1 位，有请求且写域未满时接收一个字。
        .RCLK(rclk),             // 1 位，独立读域时钟。
        .RCE(rd_req && !empty),  // 1 位，有消费者且读域非空时发出读请求。
        .ORCE(1'b1),             // 1 位，输出寄存使能常开；本例 DO_REG=0。
        .RST(reset),             // 1 位，高有效复位，复位期间禁止请求。
        .DO(fifo_q),             // 72 位，物理读总线；在有效读沿后取低 8 位。
        .FULL(full),             // 1 位，写域满标志，回到写门控。
        .EMPTY(empty),           // 1 位，读域空标志，回到读门控。
        .ALMOST_EMPTY(),         // 1 位，本例不使用提前空告警，输出留空。
        .ALMOST_FULL(),          // 1 位，本例不使用提前满告警，输出留空。
        .INJECT_SBITERR(1'b0),   // 1 位，普通工作不注入单比特错误。
        .INJECT_DBITERR(1'b0)    // 1 位，普通工作不注入双比特错误。
    );
    assign rd_data = fifo_q[7:0];
endmodule
```

## 采样与边界

读取与写入均由各自时钟采样。DO_REG=1 时需要额外考虑 ORCE；满空标志在各自域使用。ECC 配置须返回受支持的 72 位模式核对数据/校验位。

## 输入与预期

![本例时序](gtp_fifo36k_e1-timing.svg)

[WaveDrom 源文件](gtp_fifo36k_e1-timing.json)

写入 A5、3C 后等非空，再发两个读请求。列为有效事件，跨时钟的等待间隔省略；读值在各自返回有效时观察。 对照 PDS《DRM Based RAM IP》UG041002 第 56、58–59 页图 2-32、2-35 和 2-36；标志延迟取决于所选域与配置。

先向空 FIFO 写两个不同字节，再停写，等读域非空后连续读回，顺序和次数都应一致。满时保持 wr_req=1 验证 WCE 仍为 0。

[Logos2 GTP 指南](https://www.pangomicro.com/en/uploads/67142089_1729131824.pdf#page=149)；Titan2 另核对该系列的原语库声明。

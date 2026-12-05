# GTP_FIFO18K · 第一代 Logos 的硬 FIFO

**适用目标**　pangomicro / Logos。PGL22G 等 Logos 器件使用无后缀的 GTP_FIFO18K。常规 FIFO 关闭包重写和重发；三个包控制输入仍需接确定电平。wr_data 为 8 位，fifo_q 为 36 位。

## 用途

使用第一代 Logos 的 18 Kbit 硬 FIFO 在两个时钟域之间顺序传递数据。适合接收端突发写、业务端按自己的节奏读取；普通字流配置关闭包重写和重发。

## 参数与连接

两侧分用 wclk 和 rclk；顶层仿真按 PDS 模板实例化 GTP_GRS，实例名 GRS_INST。

```verilog
module gtp_fifo18k_example(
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
    wire [35:0] fifo_q;                         // 保留原语物理读口的全部位，本例消费低 8 位。
    // 两侧分用 wclk 和 rclk；顶层仿真按 PDS 模板实例化 GTP_GRS，实例名 GRS_INST。
    GTP_FIFO18K #(
        .DATA_WIDTH(8),        // 参数，8 位等宽读写，使用物理数据总线低 8 位。
        .DO_REG(0),            // 参数，关闭附加读输出寄存级，数据仍按读沿同步返回。
        .USE_EMPTY(1),         // 参数，开启 EMPTY，读侧据此禁止空读。
        .USE_FULL(1),          // 参数，开启 FULL，写侧据此禁止满写。
        .SYNC_FIFO("FALSE"),   // 参数，采用双时钟异步模式。
        .REWRITE_EN("FALSE"),  // 参数，普通字节流无需按包回滚写指针。
        .RESEND_EN("FALSE")    // 参数，普通消费不重发已经读出的包。
    )u_core(
        .WCLK(wclk),             // 1 位，写域上升沿接收新字。
        .DI({28'b0, wr_data}),   // 36 位，8 位用户字接低位，其余输入固定为 0。
        .WCE(wr_req && !full),   // 1 位，有请求且写域未满时接收一个字。
        .RCLK(rclk),             // 1 位，独立读域时钟。
        .RCE(rd_req && !empty),  // 1 位，有消费者且读域非空时发出读请求。
        .ORCE(1'b1),             // 1 位，输出寄存使能常开；本例 DO_REG=0。
        .RST(reset),             // 1 位，高有效复位，复位期间禁止请求。
        .DO(fifo_q),             // 36 位，物理读总线；在有效读沿后取低 8 位。
        .FULL(full),             // 1 位，写域满标志，回到写门控。
        .EMPTY(empty),           // 1 位，读域空标志，回到读门控。
        .ALMOST_EMPTY(),         // 1 位，本例不使用提前空告警，输出留空。
        .ALMOST_FULL(),          // 1 位，本例不使用提前满告警，输出留空。
        .WERR(1'b0),             // 1 位，关闭重写，无错误包需要撤销。
        .WEOP(1'b0),             // 1 位，关闭分包功能，不标记包尾。
        .RNAK(1'b0)              // 1 位，关闭重发，读端不请求回退。
    );
    assign rd_data = fifo_q[7:0];
endmodule
```

## 采样与边界

标准读按 RCE 接受，不能将 !EMPTY 直接解释为当前 DO 有效。默认 USE_EMPTY=0、USE_FULL=0 不适合用这两个标志作门控；PDS 2022.2-SP6.10 模型中禁用时相应标志固定为高。

## 输入与预期

![本例时序](gtp_fifo18k-timing.svg)

[WaveDrom 源文件](gtp_fifo18k-timing.json)

写入 A5、3C 后等非空，再发两个读请求。列为有效事件，跨时钟的等待间隔省略；读值在各自返回有效时观察。 对照 PDS《DRM Based RAM IP》UG021002 第 47、49–50 页图 2-32、2-35 和 2-36；标志延迟取决于所选域与配置。

复位两域后，写域在两个未满的写沿送 A5、3C。读域等待 EMPTY 撤销，再发两个有效 RCE；沿后 fifo_q[7:0] 依次为 A5、3C。第三次请求在空时被门控。独立时钟的 EMPTY 撤销拍由同步链决定。

[Logos DRM · FIFO 端口和参数表](https://pangomicro.com/en/uploads/13549826_1711095796.pdf#page=20)

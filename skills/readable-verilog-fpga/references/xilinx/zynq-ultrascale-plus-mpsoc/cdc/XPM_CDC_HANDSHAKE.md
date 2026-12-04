# XPM_CDC_HANDSHAKE · 多位控制字的一次性交付

**适用目标**　xilinx / Zynq UltraScale+ MPSoC。源域要原子交付 8 位配置字，目的域可能暂时无法接收。这里选外部握手，目的端只在有接收槽时确认。

## 用途

用请求和确认把一个多位字完整交给另一时钟域。适合低速配置更新，发送方可保持数据到握手完成，接收方一次接收同一版本的所有位。

## 参数与连接

例化 8 位总线与双向同步链。

```verilog
module xpm_cdc_handshake_example(
    input wire src_clk,
    input wire [7:0] held_word,
    input wire send_level,
    input wire dst_clk,
    input wire ack,
    output wire received,
    output wire [7:0] dst_word,
    output wire req
);

    // 例化 8 位总线与双向同步链。
    xpm_cdc_handshake #(
        .WIDTH(8),           // 参数，一次握手交付整个 8 位字。
        .DEST_EXT_HSK(1),    // 参数，由目的逻辑显式提供 dest_ack。
        .DEST_SYNC_FF(3),    // 参数，向目的域传请求的同步级数。
        .SRC_SYNC_FF(3),     // 参数，向源域传接收确认的同步级数。
        .SIM_ASSERT_CHK(1)   // 参数，启用宏的协议检查。
    )u_core(
        .src_clk(src_clk),      // 1 位，源端控制时钟。
        .src_in(held_word),     // 8 位，源寄存器保持整个在途字。
        .src_send(send_level),  // 1 位，源请求保持到 src_rcv 返回。
        .src_rcv(received),     // 1 位，源域确认，驱动四相握手回零。
        .dest_clk(dst_clk),     // 1 位，目的域时钟。
        .dest_out(dst_word),    // 8 位，目的域数据，仅在有效请求期间消费。
        .dest_req(req),         // 1 位，目的域请求电平，每次请求只消费一次。
        .dest_ack(ack)          // 1 位，目的域接受后置高，req 撤销后清零。
    );
endmodule
```

## 采样与边界

src_send 拉高前备好数据；收到 src_rcv 后撤销 src_send；待 src_rcv 清零才开始下一笔。目的端将 req 当作一次请求，不能在 req 为高的每一拍反复写寄存器。

## 输入与预期

![本例时序](xpm_cdc_handshake-timing.svg)

[WaveDrom 源文件](xpm_cdc_handshake-timing.json)

事件列跨越两个时钟域；数据从发请求至源收到确认保持稳定。

发送 A5 后使目的端停顿，再脉动接收条件。目的端只记录一次 A5，握手回零后再发 3C，共记录两字。单边时钟暂停时不应以固定目的拍数判超时。

[AMD 7 系列 XPM 库](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/Xilinx-Parameterized-Macros) · [AMD Versal AI Core XPM 库](https://docs.amd.com/r/en-US/ug1353-versal-architecture-ai-libraries/Xilinx-Parameterized-Macros) · [宏参数与端口](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries/XPM_CDC_HANDSHAKE)

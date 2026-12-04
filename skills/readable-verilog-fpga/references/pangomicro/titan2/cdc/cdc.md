# 电平、事件和多位数据：选择可验证的 CDC 连接

**适用目标**　pangomicro / Titan2 / cdc。本页采用 RTL 推断。两颗 [GTP_DFF](GTP_DFF.md) 的直接例化适用于持续电平；多位有序传输见 [双钟 FIFO](../fifo/GTP_FIFO18K_E1.md)。

下面的双寄存器结构适用于能持续足够久的单比特。普通数据总线、窄脉冲和 FIFO 指针各有不同传输条件。厂商有专用宏时，先匹配其功能，再决定是否用下面的推断结构。

## 用途

在目的时钟域可靠地观察能保持多个周期的单比特状态，例如外设就绪标志。本页给出两级寄存器的 RTL 接法；窄事件和多位事务需要各自的传输协议。

## 端口与参数

| 信号 | 域/宽度 | 要求 |
|---|---|---|
| src_level | 源域 1 位 | 源端寄存后送出，避免组合毛刺 |
| dst_clk | 目的时钟 | 两级均使用同一边沿 |
| sync_meta | 目的域第一级 | 只扇出到下一同步级，不能直接驱动状态机 |
| synced | 目的域末级 | 后续逻辑只使用末级 |
| 多位事件负载 | 源寄存器组 | 单次握手方案中，在返回 ack 前保持整个载荷 |

## 接线与时序

在目标工具中为同步链使用该族识别方法，复核 CDC 报告和物理放置。下例没有复位，先等待两个目的沿。事件可用请求 toggle 加返回 ack：源只在 req==ack_sync 时翻转；目的端发现 req_sync 改变时接收一次再回送 ack。两边初始 toggle 一致，复位期间停发。

```verilog
module cdc_example(
    input wire dst_clk,
    input wire src_level,
    output reg synced
);
    reg sync_meta;

    // sync_meta 是异步采样级。目的域后级只消费 synced。
    always @(posedge dst_clk) sync_meta <= src_level;
    always @(posedge dst_clk) synced <= sync_meta;
endmodule
```

## 输入与预期

![本例时序](cdc-timing.svg)

[时序图源文件](cdc-timing.json)

初态已稳定为低；源在第②个目的沿之前拉高并保持。理想采样下，两级同步在第③沿后输出高。

目的沿 D0 前使输入由 0 变 1 并保持，D0 后 sync_meta=1，D1 后 synced=1；贴边翻转允许多等一拍。一个短脉冲完全落在两沿之间可能丢失，必须无损时换握手或 FIFO。不要给一条 8 位计数值分别加八个双触发器后直接当作原子快照。

[Titan2 单比特同步链示例](GTP_DFF.md)

### 本系列依据

- [Titan2 系列与技术手册](https://www.pangomicro.com/product/titan_family/194.html)
- [PG2T 存储控制器资料](https://www.pangomicro.com/resources/ip/Memory/)
- [封装与 DDR lane 示例](https://www.pangomicro.com/en/uploads/17503246_1729499157.pdf)

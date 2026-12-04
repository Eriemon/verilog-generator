# 双向管脚的驱动、释放与回读

**适用目标**　altera / Agilex 7 / io。按 I/O bank 和管脚规划选择 GPIO IP，检查 I/O PLL 与源同步捕获位置。 下例为接口设计或推断接法，是否能映射取决于该料号和配置。

## 用途

让同一组管脚在发送和接收之间换向，并将管脚实际电平回读到逻辑。适合共享数据线，切换方向时须给双方留出释放时间。

## 端口与参数

| 用户端口 | 方向与位宽 | 使用条件 |
|---|---|---|
| io_pad | 顶层双向 1 位 | 约束到实际 bank 的物理脚 |
| tx_data、tx_enable | 输入，各 1 位 | 驱动期间保持数据，撤销使能后交出总线 |
| rx_data | 输出 1 位 | 回读真实管脚；异步数据另行同步 |

## 接线与时序

```verilog
module bidirectional_pad_example(
    input wire tx_enable,
    input wire tx_data,
    inout wire io_pad,
    output wire rx_data
);

    // 三态推断只在物理管脚边界，接收路径回读实际线电平。
    assign io_pad = tx_enable ? tx_data : 1'bz;
    assign rx_data = io_pad;
endmodule
```

## 输入与预期

![本例时序](bidirectional-pad-timing.svg)

[WaveDrom 源文件](bidirectional-pad-timing.json)

外部未驱动且无上拉，关闭发送时焊盘高阻。

对端释放、本端使能时分别驱动 0 和 1，检查 pad 与回读。撤销本端使能并由对端拉低，应读 0；双方释放且无上下拉时不检查确定值。开漏输出的 tx_data 恒为 0，靠释放表示 1。若生成 IP 的使能叫三态控制，先用真值表确认是否应取反。

### 本系列依据

- [Agilex 7 存储模式/IP 表](https://docs.altera.com/r/docs/683241/25.1/agilextm-7-embedded-memory-user-guide/agilextm-7-supported-embedded-memory-ips)
- [F-Tile Direct PHY](https://docs.altera.com/r/docs/683872/26.1.1/f-tile-architecture-and-pma-and-fec-direct-phy-ip-user-guide/designing-with-f-tile-pma/fec-direct-phy-ip)

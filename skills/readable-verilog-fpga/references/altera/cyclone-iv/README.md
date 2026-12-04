# Cyclone IV 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | 单端、差分和 DDIO 按 bank 和封装选 Quartus I/O 配置。 [ALTDDIO_OUT](ddio/ALTDDIO_OUT.md) |
| fifo | M9K 加控制逻辑，选择 SCFIFO/DCFIFO megafunction 并验证空满边界。 [dcfifo](fifo/dcfifo.md) |
| bram | M9K 支持 RAM、ROM、移位寄存器和 FIFO；配置双口时确认宽度与混合读写。 [altsyncram](bram/altsyncram.md) |
| ddr | 用此代存储控制器选择器核对 DDR 代际、DQS 组和允许频率。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | Cyclone IV E 与 GX 要分开；仅 GX 路线评估硬收发器，按目标器件生成 PHY。 [serdes](serdes/serdes.md) · [ALTLVDS_RX](serdes/ALTLVDS_RX.md) · [ALTLVDS_TX](serdes/ALTLVDS_TX.md) |
| cdc | 用目的时钟寄存器链或 DCFIFO；只把真正异步的路径纳入 CDC 约束。 [cdc](cdc/cdc.md) · [dcfifo](fifo/dcfifo.md) |
| clock | 选取 ALTPLL 配置，区分 I/O 与 fabric 时钟网络。 [pll](clock/pll.md) |
| lut | [lut-inference](lut/lut-inference.md) |
| ddio | 普通 I/O 的双沿采样或输出，每个时钟两个位槽。 [ALTDDIO_OUT](ddio/ALTDDIO_OUT.md) |

### 依据

- [Cyclone IV Device Handbook](https://docs.altera.com/api/khub/documents/3srzmTgxxMHVsaxzQUGqXg/content)

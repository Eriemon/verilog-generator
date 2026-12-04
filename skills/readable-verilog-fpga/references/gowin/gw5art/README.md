# GW5ART 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | 参考具体 GW5A 子系列的 GPIO bank、MIPI 能力和差分 I/O；检查封装共享功能。 [bidirectional-pad](io/bidirectional-pad.md) |
| fifo | Gowin FIFO IP 按目标型号选择同步/双时钟接口及标志提前量。 [fifo-wrapper](fifo/fifo-wrapper.md) |
| bram | Arora V 型号表分别给出 BSRAM 等容量，按目标的 BSRAM 模板配置，复核宽度及复位模式。 [ram-wrapper](bram/ram-wrapper.md) |
| ddr | 以 Arora V 的 DDR 控制器配置和封装引脚表为准，确认需要的 PHY 与校准支持。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | 产品表将硬 SERDES 列在 GW5AT/GW5AST；仅在匹配的器件与封装上生成对应通道。 [serdes](serdes/serdes.md) |
| cdc | 单比特用目的域同步链；独立时钟数据通路用双时钟 FIFO 并验证空满标志的同步延迟。 [cdc](cdc/cdc.md) |
| clock | PLL 可用量与封装相关，GT 参考时钟另按手册选脚。 [pll](clock/pll.md) |
| lut | [LUT4](lut/LUT4.md) |

### 依据

- [Arora V 子系列和收发器](https://www.gowinsemi.com/en/product/arora-v-fpga/)
- [Gowin FIFO IP 指南](https://www.gowinsemi.com/upload/database_doc/2574/document/68dc39a49d8ad.pdf)

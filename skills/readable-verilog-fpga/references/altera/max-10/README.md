# MAX 10 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | 按单/双电源型号及封装查 GPIO、差分对与仿真 I/O 标准。 [bidirectional-pad](io/bidirectional-pad.md) |
| fifo | 使用 Quartus FIFO IP 的单/双时钟模式；用 Fitter 核对 M9K 成本。 [dcfifo](fifo/dcfifo.md) |
| bram | 片上 M9K 可推断或用 RAM IP 生成，UFM 是非易失存储并有独立访问时序。 [altsyncram](bram/altsyncram.md) |
| ddr | 仅为支持 EMIF 的器件配置软控制器；支持标准、速率和封装按数据手册查。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | 源同步 LVDS 使用该系列 LVDS 接收/发送资源；系统若需带 CDR 的收发器须另核对方案。 [serdes](serdes/serdes.md) |
| cdc | RTL 同步链标记为同步器并在 Quartus 检查 metastability 报告；跨域字流用双时钟 FIFO，分别约束读写时钟。 [cdc](cdc/cdc.md) · [dcfifo](fifo/dcfifo.md) |
| clock | PLL 的补偿及外部时钟输出受管脚限制，随选定型号生成。 [pll](clock/pll.md) |
| lut | [lut-inference](lut/lut-inference.md) |
| deviceid | 片上唯一身份标识。 [unique-chip-id](deviceid/unique-chip-id.md) |

### 依据

- [MAX 10 GPIO 支持](https://docs.altera.com/r/docs/683751/25.1/max-10-general-purpose-i/o-user-guide/max-10-i/o-standards-support)
- [MAX 10 软存储控制器支持表](https://docs.altera.com/r/docs/683794/current/max-10-fpga-device-datasheet/memory-standards-supported-by-the-soft-memory-controller)

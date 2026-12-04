# Agilex 7 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | 按 I/O bank 和管脚规划选择 GPIO IP，检查 I/O PLL 与源同步捕获位置。 [bidirectional-pad](io/bidirectional-pad.md) |
| fifo | 选择 FIFO IP 与 M20K/MLAB 实现；独立时钟时检查同步器设置及报告。 [dcfifo](fifo/dcfifo.md) |
| bram | M20K、MLAB；eSRAM 需按具体器件确认。按双端口模式选择受支持的内存 IP。 [ram-wrapper](bram/ram-wrapper.md) |
| ddr | 依 F/I/M 子系列、封装和内存标准选择 EMIF IP，并保留生成的校准系统。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | 识别实际 transceiver tile。F-Tile 的自定义 PCS 可用 F-Tile PMA/FEC Direct PHY；其他 tile 查各自 IP。 [serdes](serdes/serdes.md) |
| cdc | RTL 同步链标记为同步器并在 Quartus 检查 metastability 报告；跨域字流用双时钟 FIFO，分别约束读写时钟。 [cdc](cdc/cdc.md) · [dcfifo](fifo/dcfifo.md) |
| clock | 分别核对 I/O PLL、fabric clocks 及 tile 专用参考时钟；复用生成的 SDC。 [pll](clock/pll.md) |
| lut | [lut-inference](lut/lut-inference.md) |

### 依据

- [Agilex 7 存储模式/IP 表](https://docs.altera.com/r/docs/683241/25.1/agilextm-7-embedded-memory-user-guide/agilextm-7-supported-embedded-memory-ips)
- [F-Tile Direct PHY](https://docs.altera.com/r/docs/683872/26.1.1/f-tile-architecture-and-pma-and-fec-direct-phy-ip-user-guide/designing-with-f-tile-pma/fec-direct-phy-ip)

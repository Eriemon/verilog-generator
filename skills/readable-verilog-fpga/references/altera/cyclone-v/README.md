# Cyclone V 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | 单端/差分按 bank 在 Pin Planner 配置；源同步 DDR I/O 由该族 DDIO IP 生成。 [ALTDDIO_OUT](ddio/ALTDDIO_OUT.md) |
| fifo | SCFIFO 或 DCFIFO IP；核对 show-ahead 与 q 输出寄存对读延迟的影响。 [dcfifo](fifo/dcfifo.md) |
| bram | M10K/MLAB 是资源名。用 RAM IP 或 `altsyncram` megafunction，查 Fitter 实际映射。 [altsyncram](bram/altsyncram.md) |
| ddr | 外部存储器用匹配器件的 UniPHY/EMIF 配置；SoC 型另有 HPS SDRAM 接口。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | E 没有硬收发器；GX/GT 等先按具体型号查 transceiver，再生成 Native PHY。普通 LVDS 串并转换单独选择。 [serdes](serdes/serdes.md) · [ALTLVDS_RX](serdes/ALTLVDS_RX.md) · [ALTLVDS_TX](serdes/ALTLVDS_TX.md) |
| cdc | RTL 同步链标记为同步器并在 Quartus 检查 metastability 报告；跨域字流用双时钟 FIFO，分别约束读写时钟。 [cdc](cdc/cdc.md) · [dcfifo](fifo/dcfifo.md) |
| clock | 使用该系列 PLL IP 输出时钟与 SDC，核对 compensated clock 和复位。 [pll](clock/pll.md) |
| lut | [cyclonev_lcell_comb](lut/cyclonev_lcell_comb.md) |
| ddio | 普通 I/O 的双沿采样或输出，每个时钟两个位槽。 [ALTDDIO_OUT](ddio/ALTDDIO_OUT.md) |

### 依据

- [Cyclone V 嵌入存储](https://docs.altera.com/r/docs/683375/current/cyclone-v-device-handbook-volume-1-device-interfaces-and-integration/embedded-memory-features)
- [Cyclone V 器件手册](https://community.altera.com/t5/s/jgyke29768/attachments/jgyke29768/fpga-device/81205/1/cyclone5_handbook.pdf)
- [Cyclone V GX/GT/SX/ST 收发器表](https://docs.altera.com/r/docs/683801/current/cyclone-v-device-datasheet/transceiver-specifications-for-cyclone-v-gx-gt-sx-and-st-devices)

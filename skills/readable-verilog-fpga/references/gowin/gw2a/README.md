# GW2A 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | 核对差分对和 I/O gearbox；源同步 DDR 设计还要约束输入/输出延迟。 [bidirectional-pad](io/bidirectional-pad.md) |
| fifo | FIFO IP 深宽比与读模式决定 BSRAM 数和首字延时。 [fifo-wrapper](fifo/fifo-wrapper.md) |
| bram | 用 BSRAM 指南选择 SP/SDP/DP；独立读写钟仍须声明同址冲突策略。 [SP](bram/SP.md) |
| ddr | Arora II 型号表区分 DDR3/PSRAM/HyperRAM；外接 DDR3 需按板级颗粒、DQ 组和时钟选 IP。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | LVDS 串并沿着 I/O 对和高速时钟布置；专用 transceiver 的可用性单查具体器件。 [OSER8](serdes/OSER8.md) [IDES8](serdes/IDES8.md) |
| cdc | 单比特用目的域同步链；独立时钟数据通路用双时钟 FIFO 并验证空满标志的同步延迟。 [cdc](cdc/cdc.md) |
| clock | 选择 Gowin PLL 配置并核对可用 PLL 个数和封装引脚。 [pll](clock/pll.md) |
| lut | [LUT4](lut/LUT4.md) |
| dsp | 乘法和专用运算资源。 [MULT18X18](dsp/MULT18X18.md) |
| lutram | [RAM16S4](lutram/RAM16S4.md) |

### 依据

- [Gowin B-SRAM 指南](https://www.gowinsemi.com/upload/database_doc/6/document/5b5852bfdb1b1.pdf)
- [Arora II 器件与存储接口](https://www.gowinsemi.com/en/product/arora-ii-fpga/)
- [Gowin FIFO IP 指南](https://www.gowinsemi.com/upload/database_doc/2574/document/68dc39a49d8ad.pdf)

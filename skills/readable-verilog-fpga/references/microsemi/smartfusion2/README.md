# SmartFusion2 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | 该代宏有 `BIBUF`、`INBUF_DIFF`、`OUTBUF_DIFF`、`DDR_IN`；核对 pad 方向和 OE 极性。 [BIBUF](io/BIBUF.md) |
| fifo | 用 Libero 生成 fabric FIFO，核对 LSRAM 的读延时、深宽与同步复位要求。 [fifo-wrapper](fifo/fifo-wrapper.md) |
| bram | 大 RAM 用 `RAM1K18`，小 RAM 用 `RAM64x18`；验证同址读写和读输出寄存器。 [RAM1K18](bram/RAM1K18.md) |
| ddr | 查 UG0446 的 MDDR/FDDR 与引脚占用。SmartFusion2 的 MSS 和 IGLOO2 的 HPMS 集成边界各自核对。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | 按所选 M2S/M2GL 料号的 SERDES lane、时钟与协议配置生成包装；普通 DDR_IN 为 I/O 双沿采样。 [serdes](serdes/serdes.md) |
| cdc | 跨域稳定标志用同步寄存器链，存储桥或 SERDES 恢复钟到 fabric 的数据用握手/FIFO。 [cdc](cdc/cdc.md) |
| clock | 库列 `CLKBUF`、`CLKINT`；需要倍频与相移时查本系列 CCC 配置。 [pll](clock/pll.md) |
| lut | [CFG4](lut/CFG4.md) |
| oscillator | 片内自由运行时钟源。 [RCOSC_1MHZ](oscillator/RCOSC_1MHZ.md) |

### 依据

- [SmartFusion2 / IGLOO2 Macro Library](https://ww1.microchip.com/downloads/aemdocuments/documents/fpga/ProductDocuments/UserGuides/sf2_mlg.pdf)
- [SmartFusion2 / IGLOO2 高速 DDR 接口](https://ww1.microchip.com/downloads/aemDocuments/documents/FPGA/ProductDocuments/SoC/SmartFusion2_IGLOO2_DDR_UG0446_V8.pdf)

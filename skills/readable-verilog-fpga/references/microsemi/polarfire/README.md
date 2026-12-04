# PolarFire 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | Libero I/O 宏查 `INBUF_DIFF` 等合法标准；IOD gearing 通过对应 I/O Configurator 生成。 [bidirectional-pad](io/bidirectional-pad.md) |
| fifo | 用 Libero 的 fabric FIFO 配置选择 LSRAM、深度与读/写模式，确认状态输出时钟。 [fifo-wrapper](fifo/fifo-wrapper.md) |
| bram | `RAM1K20` 为大块 RAM，`RAM64x12` 为小 RAM；按库表选模式、读写接口及寄存级。 [RAM1K20](bram/RAM1K20.md) |
| ddr | DDR3/4 由 PF_DDR3/PF_DDR4 配置并导出训练接口，核对 bank、lane 与用户时钟。 [PF_DDR4](ddr/PF_DDR4.md) |
| serdes | Transceiver Configurator 选择通道和 PLL，参考时钟宏 `PF_XCVR_REF_CLK` 按生成包装连接。 [serdes](serdes/serdes.md) |
| cdc | 跨域电平用目的域同步器，异步数据用双时钟 FIFO；分别验证复位和收发器时钟就绪。 [cdc](cdc/cdc.md) |
| clock | 使用 PF_CCC 产生内部时钟，区分普通 fabric 全局网络和收发器参考时钟。 [pll](clock/pll.md) |
| lut | [CFG4](lut/CFG4.md) |
| microsram | [RAM64x12](microsram/RAM64x12.md) |

### 依据

- [PolarFire / PolarFire SoC Macro Library](https://www.microchip.com/content/dam/mchp/documents/FPGA/swdocs/libero/pf_mlg_2025_2.pdf)
- [PolarFire 控制器与 XCVR 发布资料](https://ww1.microchip.com/downloads/aemdocuments/documents/fpga/core-docs/Libero/pf_launch/Tool/libero_soc_polarfire_release_notes.pdf)

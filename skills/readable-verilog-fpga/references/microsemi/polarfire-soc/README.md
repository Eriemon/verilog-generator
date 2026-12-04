# PolarFire SoC 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | fabric I/O 使用 PF 系列宏库；MSS I/O 与 fabric I/O 的所有权由 MSS Configurator/管脚分配共同决定。 [bidirectional-pad](io/bidirectional-pad.md) |
| fifo | fabric FIFO 使用 Libero 生成的 IP；接 MSS 总线时单独定义跨域与背压。 [fifo-wrapper](fifo/fifo-wrapper.md) |
| bram | fabric 仍查 `RAM1K20` / `RAM64x12`，与 MSS 的片内存储器分开核对。 [RAM1K20](bram/RAM1K20.md) |
| ddr | 区分 MSS DDR 子系统与 fabric 的 PF_DDR4；后者可对照 MPFS250 Video Kit 工程的 IP 版本与约束。 [PF_DDR4](ddr/PF_DDR4.md) |
| serdes | 按 MPFS 的收发器 quad 和参考时钟配置。参考工程给出了 PF_XCVR_REF_CLK 等 IP 的版本。 [serdes](serdes/serdes.md) |
| cdc | 分别记录 MSS、fabric 和 transceiver 用户时钟。多位寄存器更新用握手或 FIFO。 [cdc](cdc/cdc.md) |
| clock | MSS 时钟初始化与 fabric CCC 分开，复位释放依赖各自就绪信号。 [pll](clock/pll.md) |
| lut | [CFG4](lut/CFG4.md) |
| microsram | [RAM64x12](microsram/RAM64x12.md) |

### 依据

- [PolarFire / PolarFire SoC Macro Library](https://www.microchip.com/content/dam/mchp/documents/FPGA/swdocs/libero/pf_mlg_2025_2.pdf)
- [Microchip GitHub · Libero 工程与 IP 版本](https://github.com/microchip-fpga-solutions/mpfs250-video-kit-drm/releases)

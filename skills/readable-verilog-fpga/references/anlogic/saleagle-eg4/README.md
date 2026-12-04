# SALEAGLE EG4 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | 普通 I/O 按 EG4 封装与 bank 选电平。Eagle 库的 `EG_LOGIC_ODDRx2` 是 I/O 双沿输出资源。 [bidirectional-pad](io/bidirectional-pad.md) |
| fifo | IP 配置选目标 eRAM、单/双时钟和复位，读出延迟由本次生成实例决定。 [fifo-wrapper](fifo/fifo-wrapper.md) |
| bram | 9K/32K eRAM；Yosys Eagle 黑盒列有 `EG_PHY_BRAM`、`EG_PHY_BRAM32K`，实例参数以本机 TD 声明为准。 [EG_PHY_BRAM](bram/EG_PHY_BRAM.md) |
| ddr | EG4S20CG324 选型行列出 2M×32，EG4X15BG256 对应栏为空。区分封装内存与板上外接 DDR。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | 产品列有高速 LVDS；采用齿轮变换时核对时钟比例。需 CDR 时另取料号级硬收发器证据。 [serdes](serdes/serdes.md) |
| cdc | 跨时钟流用双时钟 FIFO；跨域标志用目的时钟同步并在时序报告复核。 [cdc](cdc/cdc.md) |
| clock | PLL 个数查选型行；输出相位、频率和全局网络从 TD 配置核对。 [pll](clock/pll.md) |
| lut | [lut-inference](lut/lut-inference.md) · [AL_MAP_LUT4](lut/AL_MAP_LUT4.md) |
| oscillator | 片内自由运行时钟源。 [EG_PHY_OSC](oscillator/EG_PHY_OSC.md) |

### 依据

- [EG4 系列选型表](https://www.anlogic.com/product/fpga/saleagle/eg4)
- [GitHub · Yosys Eagle 黑盒声明](https://github.com/YosysHQ/yosys/blob/main/techlibs/anlogic/eagle_bb.v)

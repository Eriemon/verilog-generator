# iCE40 UltraPlus 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | `SB_IO` 按具体引脚设置单/双沿寄存和 OE，LED 专用引脚另按封装说明。 [SB_IO](io/SB_IO.md) |
| fifo | 小 FIFO 用 EBR 和指针控制；独立时钟场景需双端访问的存储及 CDC 保护。 [fifo-wrapper](fifo/fifo-wrapper.md) |
| bram | `SB_RAM40_4K` 和单端口 `SB_SPRAM256KA` 的端口、休眠和初始化能力不同。 [SB_RAM40_4K](bram/SB_RAM40_4K.md) |
| ddr | 外部高速存储需要控制器、管脚和时序预算；片内 SPRAM 与外存接口分开处理。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | 按该族 I/O 能力设计源同步串并转换；硬收发器需求必须有器件依据。 [serdes](serdes/serdes.md) |
| cdc | 同一字内多位一致性用握手或异步 FIFO。同步器级数按时钟与可靠性目标选定。 [cdc](cdc/cdc.md) |
| clock | 内部高频时钟源查 `SB_HFOSC`，频率误差和外部参考要求按数据表审查。 [pll](clock/pll.md) |
| lut | [SB_LUT4](lut/SB_LUT4.md) |
| spram | 专用大容量单端口 RAM。 [SB_SPRAM256KA](spram/SB_SPRAM256KA.md) |
| oscillator | 片内自由运行时钟源。 [SB_HFOSC](oscillator/SB_HFOSC.md) |
| carry | [SB_CARRY](carry/SB_CARRY.md) |

### 依据

- [iCE40 技术库](https://www.latticesemi.com/-/media/LatticeSemi/Documents/TechnicalBriefs/FPGA-TN-02026-3-2-iCE40-Technology-Library.ashx?document_id=52206)
- [GitHub · Yosys iCE40 原语声明](https://github.com/YosysHQ/yosys/blob/main/techlibs/ice40/cells_sim.v)

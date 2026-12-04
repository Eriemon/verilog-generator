# iCE40 LP 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | `SB_IO` 通过 PIN_TYPE 选择输入/输出寄存、三态及双沿路径，核对封装和上拉能力。 [SB_IO](io/SB_IO.md) |
| fifo | 通常用 EBR 存储加逻辑读写指针；双时钟设计需单独实现并验证 CDC。 [fifo-wrapper](fifo/fifo-wrapper.md) |
| bram | `SB_RAM40_4K` 有独立读写端口；负沿变体、READ_MODE/WRITE_MODE 与 MASK 参照技术库。 [SB_RAM40_4K](bram/SB_RAM40_4K.md) |
| ddr | `SB_IO` 双沿模式可服务源同步 I/O。外部 DDR SDRAM 需另有该 part 的控制器和时序依据。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | 用 I/O 寄存器做源同步串并；LP/HX 的目标资源以 iCE40 技术库和引脚表为准。 [serdes](serdes/serdes.md) |
| cdc | 跨域稳定标志用目的域寄存链，异步 FIFO 使用同步后的 Gray 指针产生本域状态。 [cdc](cdc/cdc.md) |
| clock | 全局缓冲 `SB_GB`、PLL 族 `SB_PLL40_*` 按具体器件及封装确认可用位置。 [pll](clock/pll.md) |
| lut | [SB_LUT4](lut/SB_LUT4.md) |
| carry | [SB_CARRY](carry/SB_CARRY.md) |

### 依据

- [iCE40 技术库](https://www.latticesemi.com/-/media/LatticeSemi/Documents/TechnicalBriefs/FPGA-TN-02026-3-2-iCE40-Technology-Library.ashx?document_id=52206)
- [GitHub · Yosys iCE40 原语声明](https://github.com/YosysHQ/yosys/blob/main/techlibs/ice40/cells_sim.v)

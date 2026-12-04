# Zynq UltraScale+ MPSoC 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | `IDDRE1`/`ODDRE1`，精确延迟用本系列 I/O delay 或 SelectIO Wizard 并验证校准。 [IBUFDS](io/IBUFDS.md) · [ODDRE1](ddio/ODDRE1.md) |
| fifo | `XPM_FIFO_ASYNC` 宏，独立时钟分别观察读写侧 reset-busy 与 empty/full。 [XPM_FIFO_ASYNC](fifo/XPM_FIFO_ASYNC.md) [XPM_FIFO_SYNC](fifo/XPM_FIFO_SYNC.md) |
| bram | `RAMB36E2`；仅在含 UltraRAM 的型号选 `URAM288`，先核对使用量与级联时序。 [RAMB36E2](bram/RAMB36E2.md) [XPM_MEMORY_SDPRAM](bram/XPM_MEMORY_SDPRAM.md) |
| ddr | PL DDR 由 Memory IP 生成；MPSoC PS DDR 由 PS 配置，明确 AXI 接口归属。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | `GTHE4_CHANNEL`/`GTYE4_CHANNEL` 仅限相应 GT 类型；SelectIO 串并转换独立核对。 [serdes](serdes/serdes.md) [ISERDESE3](serdes/ISERDESE3.md) · [OSERDESE3](serdes/OSERDESE3.md) |
| cdc | 宏 `XPM_CDC_SINGLE` 用于稳定的单比特电平；事件用脉冲/握手宏，数据流用异步 FIFO。验证目的域采样与复位释放。 [XPM_CDC_SINGLE](cdc/XPM_CDC_SINGLE.md) [XPM_CDC_HANDSHAKE](cdc/XPM_CDC_HANDSHAKE.md) · [XPM_CDC_PULSE](cdc/XPM_CDC_PULSE.md) · [XPM_CDC_ASYNC_RST](cdc/XPM_CDC_ASYNC_RST.md) |
| clock | `MMCME4_ADV`、`BUFG_GT`；后者用于 GT 时钟路径。 [pll](clock/pll.md) |
| lut | [LUT4](lut/LUT4.md) · [LUT6](lut/LUT6.md) · [LUT6_2](lut/LUT6_2.md) |
| xpm | [XPM_FIFO_ASYNC](fifo/XPM_FIFO_ASYNC.md) · [XPM_FIFO_SYNC](fifo/XPM_FIFO_SYNC.md) · [XPM_MEMORY_SDPRAM](bram/XPM_MEMORY_SDPRAM.md) · [XPM_CDC_SINGLE](cdc/XPM_CDC_SINGLE.md) · [XPM_CDC_HANDSHAKE](cdc/XPM_CDC_HANDSHAKE.md) · [XPM_CDC_PULSE](cdc/XPM_CDC_PULSE.md) · [XPM_CDC_ASYNC_RST](cdc/XPM_CDC_ASYNC_RST.md) |
| carry | [CARRY8](carry/CARRY8.md) |
| ddio | 普通 I/O 的双沿采样或输出，每个时钟两个位槽。 [ODDRE1](ddio/ODDRE1.md) |
| dsp | 乘法和专用运算资源。 [DSP48E2](dsp/DSP48E2.md) |
| transceiver | 高速收发器的专用参考时钟。 [IBUFDS_GTE4](transceiver/IBUFDS_GTE4.md) |
| uram | [URAM288_BASE](uram/URAM288_BASE.md) |

### 依据

- [UG974 器件库](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries)
- [AMD UNISIM RAMB36E2 声明](https://github.com/Xilinx/XilinxUnisimLibrary/blob/master/verilog/src/unisims/RAMB36E2.v)

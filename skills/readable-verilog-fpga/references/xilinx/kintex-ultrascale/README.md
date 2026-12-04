# Kintex UltraScale 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | `IBUFDS`、`IDDRE1`/`ODDRE1`；与 7 系列的复位和数据沿分别比对。 [IBUFDS](io/IBUFDS.md) · [ODDRE1](ddio/ODDRE1.md) |
| fifo | `FIFO18E2`/`FIFO36E2` 或 FIFO Generator；检查首字直通和复位同步。 [XPM_FIFO_ASYNC](fifo/XPM_FIFO_ASYNC.md) [XPM_FIFO_SYNC](fifo/XPM_FIFO_SYNC.md) |
| bram | `RAMB18E2`/`RAMB36E2`；核对级联、输出寄存器、ECC 与宽度。 [RAMB36E2](bram/RAMB36E2.md) [XPM_MEMORY_SDPRAM](bram/XPM_MEMORY_SDPRAM.md) |
| ddr | 用 UltraScale Memory IP 建 PHY/controller，按器件和 bank 确定 DQS 分组并等待校准。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | `ISERDESE3`/`OSERDESE3` 为 SelectIO；硬 GTH 从 GT Wizard 选通道和 common，按 part 核对 E3 代。 [serdes](serdes/serdes.md) [ISERDESE3](serdes/ISERDESE3.md) · [OSERDESE3](serdes/OSERDESE3.md) |
| cdc | 宏 `XPM_CDC_SINGLE` 用于稳定的单比特电平；事件用脉冲/握手宏，数据流用异步 FIFO。验证目的域采样与复位释放。 [XPM_CDC_SINGLE](cdc/XPM_CDC_SINGLE.md) [XPM_CDC_HANDSHAKE](cdc/XPM_CDC_HANDSHAKE.md) · [XPM_CDC_PULSE](cdc/XPM_CDC_PULSE.md) · [XPM_CDC_ASYNC_RST](cdc/XPM_CDC_ASYNC_RST.md) |
| clock | `BUFGCE`、`MMCME3_ADV`；核对时钟区域和反馈路径。 [pll](clock/pll.md) |
| lut | [LUT4](lut/LUT4.md) · [LUT6](lut/LUT6.md) · [LUT6_2](lut/LUT6_2.md) |
| xpm | [XPM_FIFO_ASYNC](fifo/XPM_FIFO_ASYNC.md) · [XPM_FIFO_SYNC](fifo/XPM_FIFO_SYNC.md) · [XPM_MEMORY_SDPRAM](bram/XPM_MEMORY_SDPRAM.md) · [XPM_CDC_SINGLE](cdc/XPM_CDC_SINGLE.md) · [XPM_CDC_HANDSHAKE](cdc/XPM_CDC_HANDSHAKE.md) · [XPM_CDC_PULSE](cdc/XPM_CDC_PULSE.md) · [XPM_CDC_ASYNC_RST](cdc/XPM_CDC_ASYNC_RST.md) |
| carry | [CARRY8](carry/CARRY8.md) |
| ddio | 普通 I/O 的双沿采样或输出，每个时钟两个位槽。 [ODDRE1](ddio/ODDRE1.md) |
| dsp | 乘法和专用运算资源。 [DSP48E2](dsp/DSP48E2.md) |
| transceiver | 高速收发器的专用参考时钟。 [IBUFDS_GTE3](transceiver/IBUFDS_GTE3.md) |

### 依据

- [UG974 器件库](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries)
- [AMD UNISIM RAMB36E2 声明](https://github.com/Xilinx/XilinxUnisimLibrary/blob/master/verilog/src/unisims/RAMB36E2.v)

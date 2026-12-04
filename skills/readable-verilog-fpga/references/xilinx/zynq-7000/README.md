# Zynq-7000 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | 原语 `IBUFDS`/`OBUFDS`、`ODDR`/`IDDR`。按 bank、差分对及采样边沿选型。 [IBUFDS](io/IBUFDS.md) · [ODDR](ddio/ODDR.md) |
| fifo | `FIFO18E1`/`FIFO36E1` 是块 RAM FIFO 原语；按读写时钟关系检查模式、复位和标志延迟。 [XPM_FIFO_ASYNC](fifo/XPM_FIFO_ASYNC.md) [XPM_FIFO_SYNC](fifo/XPM_FIFO_SYNC.md) · [FIFO18E1](fifo/FIFO18E1.md) |
| bram | `RAMB18E1`/`RAMB36E1`；从推断模板起步，要求确定的 byte enable 或同址行为时核对 WRITE_MODE。 [RAMB18E1](bram/RAMB18E1.md) [XPM_MEMORY_SDPRAM](bram/XPM_MEMORY_SDPRAM.md) |
| ddr | PL 外部 DRAM 用匹配 part 与引脚的 MIG 配置；Zynq 的 PS DDR 通过 PS 系统接口访问。 [MIG_APP](ddr/MIG_APP.md) |
| serdes | SelectIO 用 `ISERDESE2`/`OSERDESE2`。GT 另查型号：Artix-7 查 GTP，Kintex-7 查 GTX；Spartan-7 无硬 GT。 [OSERDESE2](serdes/OSERDESE2.md) [ISERDESE2](serdes/ISERDESE2.md) |
| cdc | 宏 `XPM_CDC_SINGLE` 用于稳定的单比特电平；事件用脉冲/握手宏，数据流用异步 FIFO。验证目的域采样与复位释放。 [XPM_CDC_SINGLE](cdc/XPM_CDC_SINGLE.md) [XPM_CDC_HANDSHAKE](cdc/XPM_CDC_HANDSHAKE.md) · [XPM_CDC_PULSE](cdc/XPM_CDC_PULSE.md) · [XPM_CDC_ASYNC_RST](cdc/XPM_CDC_ASYNC_RST.md) |
| clock | `BUFG`、`MMCME2_BASE`、`PLLE2_BASE`；按输入范围与反馈配置锁定后释放逻辑。 [MMCME2_BASE](clock/MMCME2_BASE.md) |
| lut | [LUT4](lut/LUT4.md) · [LUT6](lut/LUT6.md) · [LUT6_2](lut/LUT6_2.md) |
| xpm | [XPM_FIFO_ASYNC](fifo/XPM_FIFO_ASYNC.md) · [XPM_FIFO_SYNC](fifo/XPM_FIFO_SYNC.md) · [XPM_MEMORY_SDPRAM](bram/XPM_MEMORY_SDPRAM.md) · [XPM_CDC_SINGLE](cdc/XPM_CDC_SINGLE.md) · [XPM_CDC_HANDSHAKE](cdc/XPM_CDC_HANDSHAKE.md) · [XPM_CDC_PULSE](cdc/XPM_CDC_PULSE.md) · [XPM_CDC_ASYNC_RST](cdc/XPM_CDC_ASYNC_RST.md) |
| carry | [CARRY4](carry/CARRY4.md) |
| ddio | 普通 I/O 的双沿采样或输出，每个时钟两个位槽。 [ODDR](ddio/ODDR.md) |
| transceiver | 高速串行收发器的参考时钟、复位与链路就绪。 [GT_RESET](transceiver/GT_RESET.md) · [IBUFDS_GTE2](transceiver/IBUFDS_GTE2.md) |
| dsp | 乘法和专用运算资源。 [DSP48E1](dsp/DSP48E1.md) |
| srl | 用 LUT 存储位实现移位寄存器。 [SRL16E](srl/SRL16E.md) |
| configuration | 配置通路和配置数据。 [USR_ACCESSE2](configuration/USR_ACCESSE2.md) |
| analog | 片上模数转换与系统监测。 [XADC](analog/XADC.md) |

### 依据

- [UG953 器件库](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries)
- [MIG 用户接口](https://docs.amd.com/r/en-US/mig/User-Interface)

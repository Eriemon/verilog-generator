# Versal AI Core 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | 按 XPIO/HDIO 选 bank。XPIO 原生高速接口查 XPHY，保存 Wizard 生成的管脚与时序约束。 [bidirectional-pad](io/bidirectional-pad.md) |
| fifo | `XPM_FIFO_ASYNC` 宏由 Vivado 映射；声明读延迟和复位期间的禁止操作。 [XPM_FIFO_ASYNC](fifo/XPM_FIFO_ASYNC.md) [XPM_FIFO_SYNC](fifo/XPM_FIFO_SYNC.md) |
| bram | `RAMB36E5`，按 UG1353 核对宽深及级联；选用 UltraRAM 时按 part 再查。 [RAMB36E5](bram/RAMB36E5.md) [XPM_MEMORY_SDPRAM](bram/XPM_MEMORY_SDPRAM.md) |
| ddr | DDRMC 配合 AXI NoC 配置，分别记录内存通道、PHY 管脚与 NoC 地址映射。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | 硬 GT 检查 GT quad 的位置与参考时钟；含对应 GTY 的器件查 `GTYE5_QUAD`。 [serdes](serdes/serdes.md) · [XPHY](serdes/XPHY.md) |
| cdc | 宏 `XPM_CDC_SINGLE` 用于稳定的单比特电平；事件用脉冲/握手宏，数据流用异步 FIFO。验证目的域采样与复位释放。 [cdc](cdc/cdc.md) [XPM_CDC_HANDSHAKE](cdc/XPM_CDC_HANDSHAKE.md) · [XPM_CDC_PULSE](cdc/XPM_CDC_PULSE.md) · [XPM_CDC_ASYNC_RST](cdc/XPM_CDC_ASYNC_RST.md) |
| clock | Clocking Wizard 选择 CMT 和合法输入/输出频率；XPHY/GT 的参考时钟另行约束。 [pll](clock/pll.md) |
| lut | [LUT4](lut/LUT4.md) · [LUT6](lut/LUT6.md) · [LUT6_2](lut/LUT6_2.md) |
| xpm | [XPM_FIFO_ASYNC](fifo/XPM_FIFO_ASYNC.md) · [XPM_FIFO_SYNC](fifo/XPM_FIFO_SYNC.md) · [XPM_MEMORY_SDPRAM](bram/XPM_MEMORY_SDPRAM.md) · [XPM_CDC_HANDSHAKE](cdc/XPM_CDC_HANDSHAKE.md) · [XPM_CDC_PULSE](cdc/XPM_CDC_PULSE.md) · [XPM_CDC_ASYNC_RST](cdc/XPM_CDC_ASYNC_RST.md) |

### 依据

- [UG1353 库与异步 FIFO](https://docs.amd.com/r/en-US/ug1353-versal-architecture-ai-libraries/XPM_FIFO_ASYNC)
- [AMD 器件资源分类](https://docs.amd.com/r/2025.1-English/ug909-vivado-partial-reconfiguration/Design-Elements-Inside-Reconfigurable-Modules)

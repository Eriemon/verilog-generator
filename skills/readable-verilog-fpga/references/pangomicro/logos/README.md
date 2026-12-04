# Logos 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | `GTP_INBUF` 单端输入；差分与双沿按本族 GTP 表和封装约束选型。 [GTP_INBUFDS](io/GTP_INBUFDS.md) |
| fifo | 使用 PDS 对应系列的物理 FIFO，逐项核对模式、空满门控与复位。 [GTP_FIFO18K](fifo/GTP_FIFO18K.md) |
| bram | `GTP_DRM9K`/`GTP_DRM18K` 按端口模式选择，按 byte enable 与读写冲突设置实例参数。 [GTP_DRM18K](bram/GTP_DRM18K.md) |
| ddr | PGL22G 数据手册列有 HMEMC；按具体料号、外存类型及 PHY 引脚生成接口。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | I/O ISERDES/OSERDES 用于源同步串并；高速 transceiver 另查具体料号的 HSST 配置。 [serdes](serdes/serdes.md) [GTP_ISERDES](serdes/GTP_ISERDES.md) · [GTP_OSERDES](serdes/GTP_OSERDES.md) |
| cdc | 先按时钟关系选 FIFO 模式。稳定单比特经目的域同步链；脉冲用握手，流数据用经该系列验证的异步 FIFO。 [cdc](cdc/cdc.md) |
| clock | `GTP_CLKBUFGMUX` 的切换模式随族而异，Logos 按该族支持的 NORMAL/NEGEDGE 配置。 [pll](clock/pll.md) |
| lut | [GTP_LUT4](lut/GTP_LUT4.md) · [GTP_LUT6](lut/GTP_LUT6.md) |

### 依据

- [Logos GTP 原语指南](https://pangomicro.com/en/uploads/41390768_1711095922.pdf)
- [Logos 数据手册](https://www.pangomicro.com/en/uploads/43087615_1711095655.pdf)

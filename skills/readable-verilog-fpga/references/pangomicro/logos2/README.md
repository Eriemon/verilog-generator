# Logos2 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | `GTP_INBUF`；请使用 UG040006 的 I/O bank 和电平表，特别核对差分终端。 [GTP_INBUFDS](io/GTP_INBUFDS.md) |
| fifo | `GTP_FIFO18K_E1` 有专用宽度和写入限制；混合位宽或字节写使能查可替代的 RAM 配置。 [GTP_FIFO18K_E1](fifo/GTP_FIFO18K_E1.md) [GTP_FIFO36K_E1](fifo/GTP_FIFO36K_E1.md) |
| bram | `GTP_DRM36K_E1`。一个 36 Kb 块可按手册分成两个 18 Kb 存储单元。 [GTP_DRM36K_E1](bram/GTP_DRM36K_E1.md) |
| ddr | 按 PG2L 料号、封装选择控制器/PHY，DQS 分组应查 IP 指南对应 pin table。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | 从 PG2L25H/50H/100H 等型号的 SERDES lane 表开始，随后导出与选定位置匹配的包装。 [GTP_ISERDES_E2](serdes/GTP_ISERDES_E2.md) · [GTP_OSERDES_E2](serdes/GTP_OSERDES_E2.md) |
| cdc | 先按时钟关系选 FIFO 模式。稳定单比特经目的域同步链；脉冲用握手，流数据用经该系列验证的异步 FIFO。 [cdc](cdc/cdc.md) · [GTP_FIFO18K_E1](fifo/GTP_FIFO18K_E1.md) |
| clock | 在 PDS 时钟资源/IP 配置中查 PLL、反馈与输出网络，保留生成的约束。 [pll](clock/pll.md) |
| lut | [GTP_LUT4](lut/GTP_LUT4.md) · [GTP_LUT6](lut/GTP_LUT6.md) |
| transceiver | 高速串行收发器的参考时钟、复位与链路就绪。 [HSSTLP](transceiver/HSSTLP.md) |
| dsp | [GTP_APM_E2](dsp/GTP_APM_E2.md) |
| oscillator | [GTP_OSC_E4](oscillator/GTP_OSC_E4.md) |
| deviceid | [GTP_UDID](deviceid/GTP_UDID.md) |

### 依据

- [Logos2 GTP 分类与 FIFO18K_E1](https://www.pangomicro.com/en/uploads/67142089_1729131824.pdf)
- [Logos2 数据手册](https://www.pangomicro.com/en/uploads/13964872_1729131653.pdf)
- [PG2L/PG2T DDR 引脚表](https://www.pangomicro.com/en/uploads/17503246_1729499157.pdf)

# Stratix 10 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | 按具体 bank 与速度级配置 GPIO IP 和源同步时序。 [bidirectional-pad](io/bidirectional-pad.md) |
| fifo | 使用 Quartus FIFO IP 并核对 M20K 占用、选定读模式和跨域延迟。 [dcfifo](fifo/dcfifo.md) |
| bram | GX/SX 查 M20K/MLAB；MX 另有 eSRAM，须以型号表核准。 [ram-wrapper](bram/ram-wrapper.md) |
| ddr | 外部 DDR 查对应 EMIF IP。MX 的封装内存与通用 DDR 管脚/校准分别配置。 [EMIF-Avalon-MM](ddr/EMIF-Avalon-MM.md) |
| serdes | PHY 必须按具体 transceiver tile 与封装生成；核对 lane、参考时钟和 reset controller。 [serdes](serdes/serdes.md) |
| cdc | 跨独立时钟的 payload 使用 DCFIFO 或握手；分别检查收发器用户时钟和 fabric 域。 [cdc](cdc/cdc.md) · [dcfifo](fifo/dcfifo.md) |
| clock | 检查 I/O PLL 与 transceiver PLL 的来源和约束。 [pll](clock/pll.md) |
| lut | [lut-inference](lut/lut-inference.md) |

### 依据

- [Stratix 10 GX/SX 嵌入存储](https://docs.altera.com/r/docs/683729/current/stratix-10-gx/sx-device-overview/internal-embedded-memory)
- [Stratix 10 MX 资源差异](https://docs.altera.com/r/docs/683149/current/stratix-10-mx-dram-system-in-package-device-overview/internal-embedded-memory)

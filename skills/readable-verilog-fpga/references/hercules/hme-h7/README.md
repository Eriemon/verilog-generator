# HME-H7 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | H7P20 有多种封装，与 H7 pinlist、IO 用户手册逐脚对照；LQFP176 的 LVDS 通道列为 0。 [bidirectional-pad](io/bidirectional-pad.md) |
| fifo | 需要 FIFO 时先确认 H7 IP 目录支持的时钟模式；无对应 IP 时使用同步 FIFO 或带 Gray 指针的跨域 FIFO 并核对 EMB 映射。 [HME_FIFO](fifo/HME_FIFO.md) |
| bram | 资源名 EMB。依据 H7 EMB 用户手册选 RAM 组织，在工具导出实例声明后填写位宽、写使能和读延迟。 [ram-wrapper](bram/ram-wrapper.md) |
| ddr | H7 产品页给出 SRAM/pSRAM 应用指南。需要外部 DDR SDRAM 时，另取该料号的 PHY/控制器证据。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | 部分封装有 LVDS 通道，另有 MIPI 接口方案；需要高速硬收发器时查具体器件与封装的专用通道。 [serdes](serdes/serdes.md) |
| cdc | H7 多域逻辑对单比特状态做目的域同步；EMB 双口跨时钟传数据须有协议或 FIFO 控制。 [cdc](cdc/cdc.md) · [HME_FIFO](fifo/HME_FIFO.md) |
| clock | H7 独立时钟资源/PLL 指南，分别检查全局时钟路径、PLL 配置和锁定后的释放。 [pll](clock/pll.md) |
| lut | [lut-inference](lut/lut-inference.md) |
| dsp | 乘法和专用运算资源。 [signed-mult-inference](dsp/signed-mult-inference.md) |

### 依据

- [H7P20 型号及封装对照、EMB/IO/PLL 指南](https://www.hercules-micro.com/index/index/core?id=16)
- [HME IP 目录及适用器件](https://en.hercules-micro.com/index/index/community)

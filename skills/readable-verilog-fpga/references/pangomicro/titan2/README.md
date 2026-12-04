# Titan2 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | 单端、差分、三态及双沿 I/O。 [GTP_INBUF](io/GTP_INBUF.md) · [GTP_INBUFDS](io/GTP_INBUFDS.md) · [GTP_INBUFE](io/GTP_INBUFE.md) · [GTP_INBUFEDS](io/GTP_INBUFEDS.md) · [GTP_INBUFG](io/GTP_INBUFG.md) · [GTP_INBUFGDS](io/GTP_INBUFGDS.md) · [GTP_OUTBUF](io/GTP_OUTBUF.md) · [GTP_OUTBUFDS](io/GTP_OUTBUFDS.md) · [GTP_OUTBUFT](io/GTP_OUTBUFT.md) · [GTP_OUTBUFTDS](io/GTP_OUTBUFTDS.md) · [GTP_IOBUF](io/GTP_IOBUF.md) · [GTP_IOBUFDS](io/GTP_IOBUFDS.md) · [GTP_IDDR_E1](ddio/GTP_IDDR_E1.md) · [GTP_ODDR_E1](ddio/GTP_ODDR_E1.md) · [bidirectional-pad](io/bidirectional-pad.md) |
| fifo | 使用 Titan2 的物理 FIFO，逐项核对模式、空满门控与复位。 [GTP_FIFO36K_E1](fifo/GTP_FIFO36K_E1.md) · [GTP_FIFO18K_E1](fifo/GTP_FIFO18K_E1.md) |
| bram | 块 RAM 的 18 位组织和字节写选通。 · [GTP_DRM36K_E1](bram/GTP_DRM36K_E1.md) · [GTP_DRM18K_E1](bram/GTP_DRM18K_E1.md) · [ram-wrapper](bram/ram-wrapper.md) |
| ddr | 按封装和存储颗粒生成 HMIC 控制器与 PHY（Titan2 IP 为 ips2t_hmic_s）。下列原语展示物理数据延迟，后附控制器用户接口。 · [ddr-interface](ddr/ddr-interface.md) |
| serdes | HSSTHP 的专用参考钟及 lane 启动边界；普通 I/O 收发使用 ISERDES/OSERDES；字时钟缓冲见 [GTP_ISERDES_FIFO](serdes/GTP_ISERDES_FIFO.md) · [GTP_OSERDES_FIFO](serdes/GTP_OSERDES_FIFO.md)。 · [serdes](serdes/serdes.md) · [GTP_ISERDES_E2](serdes/GTP_ISERDES_E2.md) · [GTP_OSERDES_E2](serdes/GTP_OSERDES_E2.md) |
| cdc | 稳定单比特用两级触发器同步，跨域数据流选双钟 FIFO。 [GTP_DFF](cdc/GTP_DFF.md) · [cdc](cdc/cdc.md) |
| clock | 静态 PLL 倍分频、全局与区域网络、I/O 分频。 [GTP_CLKBUFG](clock/GTP_CLKBUFG.md) · [GTP_CLKBUFR](clock/GTP_CLKBUFR.md) · [GTP_IOCLKDIV_E2](clock/GTP_IOCLKDIV_E2.md) · [GTP_CLKBUFGCE](clock/GTP_CLKBUFGCE.md) · [GTP_GPLL](clock/GTP_GPLL.md) · [GTP_PPLL](clock/GTP_PPLL.md) · [pll](clock/pll.md) · [GTP_CLKBUFGMUX_E2](clock/GTP_CLKBUFGMUX_E2.md) |
| lut | 宽 LUT、半加器与专用进位链。 · [GTP_LUT6D](lut/GTP_LUT6D.md) · [GTP_MUX2LUT7](lut/GTP_MUX2LUT7.md) · [GTP_MUX2LUT8](lut/GTP_MUX2LUT8.md) · [GTP_LUT1](lut/GTP_LUT1.md) · [GTP_LUT2](lut/GTP_LUT2.md) · [GTP_LUT3](lut/GTP_LUT3.md) · [GTP_LUT5](lut/GTP_LUT5.md) · [GTP_LUT7](lut/GTP_LUT7.md) · [GTP_LUT8](lut/GTP_LUT8.md) · [GTP_LUT4](lut/GTP_LUT4.md) · [GTP_LUT6](lut/GTP_LUT6.md) |
| lutram | CLM 或逻辑单元内的分布式读写存储器。 [GTP_RAM128X1DP](lutram/GTP_RAM128X1DP.md) · [GTP_RAM128X1SP](lutram/GTP_RAM128X1SP.md) · [GTP_RAM256X1SP](lutram/GTP_RAM256X1SP.md) · [GTP_RAM32X1DP](lutram/GTP_RAM32X1DP.md) · [GTP_RAM32X1SP](lutram/GTP_RAM32X1SP.md) · [GTP_RAM32X2DP](lutram/GTP_RAM32X2DP.md) · [GTP_RAM32X2SP](lutram/GTP_RAM32X2SP.md) · [GTP_RAM64X1DP](lutram/GTP_RAM64X1DP.md) · [GTP_RAM64X1SP](lutram/GTP_RAM64X1SP.md) |
| rom | 用逻辑单元的 INIT 位平面实现异步只读表。 [GTP_ROM128X1](rom/GTP_ROM128X1.md) · [GTP_ROM256X1](rom/GTP_ROM256X1.md) · [GTP_ROM32X1](rom/GTP_ROM32X1.md) · [GTP_ROM32X2](rom/GTP_ROM32X2.md) · [GTP_ROM64X1](rom/GTP_ROM64X1.md) |
| iodelay | 物理 I/O 数据路径的延迟与 tap 选择。 [GTP_IODELAY_E2](iodelay/GTP_IODELAY_E2.md) |
| ddio | 普通 I/O 的双沿采样或输出，每个时钟两个位槽。 [GTP_IDDR_E1](ddio/GTP_IDDR_E1.md) · [GTP_ODDR_E1](ddio/GTP_ODDR_E1.md) |
| carry | 专用组合进位链。 [GTP_LUT6CARRY](carry/GTP_LUT6CARRY.md) |
| transceiver | 高速串行收发器的参考时钟、复位与链路就绪。 [GTP_HSSTHP_BUFDS](transceiver/GTP_HSSTHP_BUFDS.md) |
| dsp | [GTP_APM_E2](dsp/GTP_APM_E2.md) |
| oscillator | [GTP_OSC_E4](oscillator/GTP_OSC_E4.md) |
| deviceid | [GTP_UDID](deviceid/GTP_UDID.md) |

本页具名原语以 Titan2 综合库中的 `syn/lib/generic/titan2.v` 为准。管脚复用、bank 和时钟可达性还需按具体封装检查。DDR 的 HMIC 与高速串行 lane 的协议、通道数和复位序列由选定 IP 配置决定。

### 系列库与手册覆盖

Titan2 综合声明还包含其他单元。例如，HSSTHP 完整通道的 `GTP_HSSTHP_HPLL`、`GTP_HSSTHP_LANE` 需由线速率、编码、参考钟和板级通道配置决定；本目录已展开参考钟缓冲。综合声明中的 `*_DFT` 为测试接口。查询族内可用声明时使用 `syn/lib/generic/titan2.v`；公共仿真模型目录还含其他系列。

### 依据

- [Titan2 系列与技术手册](https://www.pangomicro.com/product/titan_family/194.html)
- [PG2T 存储控制器资料](https://www.pangomicro.com/resources/ip/Memory/)
- [封装与 DDR lane 示例](https://www.pangomicro.com/en/uploads/17503246_1729499157.pdf)

# EQ6HL9 资源

| 资源 | 本系列选型与本地手册 |
|---|---|
| io | 按裸芯片或 SiP 的实际封装表确定 I/O；EQ6HL9S-M5CSG100 还涉及 MCU 与 fabric 的连接。 [bidirectional-pad](io/bidirectional-pad.md) |
| fifo | 查该 SKU 的存储/IP 模板确认 FIFO 模式；异步场景另核对指针与复位。 [fifo-wrapper](fifo/fifo-wrapper.md) |
| bram | EQ6HL9S-M5 的 fabric 集成 288 Kb RAM。选择具体深宽和端口时查 UG212 与工具的 RAM 包装。 [ram-wrapper](bram/ram-wrapper.md) |
| ddr | 从系统原理图区分 MCU 外设、封装内存和 FPGA 的外部数据通路；外接 DDR 要先核对 PHY 与引脚。 [ddr-interface](ddr/ddr-interface.md) |
| serdes | 按具体封装核对差分与串行能力；需 CDR 时以型号级收发器表为依据。 [serdes](serdes/serdes.md) |
| cdc | 跨 MCU/fabric 数据采用握手或双时钟队列；记录目的域时钟和状态同步延迟。 [cdc](cdc/cdc.md) |
| clock | 查 UG212 时钟资源和 PLL 配置；分别处理 fabric 与 MCU 复位边界。 [pll](clock/pll.md) |
| lut | [lut-inference](lut/lut-inference.md) |

### 依据

- [EQ6HL9S-M5 与 UG212 索引](https://www.ehiway.cn/uploads_file/20241220/20241220184916_733.pdf#page=17)

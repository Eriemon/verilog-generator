# 片上互连、平台外围与调试连接
先分清 FPGA 是请求者、目标、调试适配器还是被调试器件。调试协议、探针接头与器件专用调试资源分别列出。

## TileLink
根据能力选择 TL-UL、TL-UH 或 TL-C，不假定所有端口都有五个通道。

详细设计：[TileLink](fabric-debug/tilelink.md)

## TL-UL | TileLink UL
无缓存轻量子集，确定 Get/Put 与单拍访问能力。

详细设计：[TL-UL](fabric-debug/tl-ul.md)

## TL-UH | TileLink UH
无缓存高性能子集，逐项协商多拍及原子操作。

详细设计：[TL-UH](fabric-debug/tl-uh.md)

## TL-C | TileLink C
一致性子集，在 A/D 之外增加 Probe、Release 与 GrantAck 路径。

详细设计：[TL-C](fabric-debug/tl-c.md)

## PLB | PLBv46 | Processor Local Bus
面向遗留 IBM/Xilinx PLB 系统，确认版本和仲裁器。

详细设计：[PLB](fabric-debug/plb.md)

## OCP | Open Core Protocol
确认 OCP 配置文件及可选请求、数据和应答阶段。

详细设计：[OCP](fabric-debug/ocp.md)

## OPB | On-Chip Peripheral Bus
按遗留 IBM/Xilinx OPB 总线和具体 IPIF 包装确定从端接口。

详细设计：[OPB](fabric-debug/opb.md)

## NoC | Network on Chip | Network-on-Chip
NoC 是互连架构，先选择接入协议、端点和网络配置。

详细设计：[NoC](fabric-debug/noc.md)

## JTAG | IEEE 1149.1
区分 FPGA 作为 TAP target 与作为外部链 master。

详细设计：[JTAG](fabric-debug/jtag.md)

## SWD | Serial Wire Debug
两线串行调试，SWDIO 在请求、应答与数据阶段换向。

详细设计：[SWD](fabric-debug/swd.md)

## J-Link | JLink | SEGGER J-Link
探针和接头选择入口，实际传输另选 JTAG 或 SWD。

详细设计：[J-Link](fabric-debug/j-link.md)

## LPC | Low Pin Count
Intel LPC 主机到低速外围，四位 LAD 多阶段复用。

详细设计：[LPC](fabric-debug/lpc.md)

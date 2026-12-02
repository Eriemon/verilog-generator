# 网络、工业通信与位置反馈
选择承载层和本地端点，确认哪些帧由 FPGA 解析、哪些由现有栈或现场总线控制器处理。EtherNet/IP 指 ODVA CIP，SSI 在本族指绝对编码器。

## UDP
按数据报交付，确认 IP 版本、端口、长度与校验和策略。

详细设计：[UDP](industrial/udp.md)

## TCP
按连接交付有序字节流，区分应用记录和 TCP 分段。

详细设计：[TCP](industrial/tcp.md)

## PTP | IEEE 1588
在规定的 MAC/PHY 时间戳点关联事件与精确时钟。

详细设计：[PTP](industrial/ptp.md)

## Modbus
先选择 RTU、ASCII 或 TCP，再定义寄存器映射与功能码。

详细设计：[Modbus](industrial/modbus.md)

## Modbus-RTU | Modbus RTU
串行 ADU，按静默间隔定界并验证 CRC。

详细设计：[Modbus-RTU](industrial/modbus-rtu.md)

## Modbus-ASCII
串行 ASCII ADU，按冒号、十六进制字符和 CR/LF 定界。

详细设计：[Modbus-ASCII](industrial/modbus-ascii.md)

## Modbus-TCP | Modbus/TCP
基于 TCP 字节流的 MBAP 定界和事务标识关联。

详细设计：[Modbus-TCP](industrial/modbus-tcp.md)

## EtherCAT
ESC 实时处理以太网帧，FPGA 应用通过 PDI 或过程映像读写 PDO。

详细设计：[EtherCAT](industrial/ethercat.md)

## POWERLINK | Ethernet POWERLINK | EPL
以太网周期调度；区分 Managing Node、Controlled Node 及过程映像边界。

详细设计：[POWERLINK](industrial/powerlink.md)

## PROFINET | PROFINET IO
区分 IO-Controller/Device、周期 RT/IRT 与非周期记录访问。

详细设计：[PROFINET](industrial/profinet.md)

## PROFIBUS-DP | PROFIBUS DP
确认 DP-V0/V1/V2 和站角色；区分 RS-485 物理接口与站控制器用户侧。

详细设计：[PROFIBUS-DP](industrial/profibus-dp.md)

## EtherNet-IP | EtherNet/IP
ODVA 的 CIP 工业以太网接口；选择 Scanner/Adapter 及显式或隐式消息。

详细设计：[EtherNet-IP](industrial/ethernet-ip.md)

## CANopen
在已选 CAN 控制器上区分过程数据 PDO、参数访问 SDO 及 NMT/heartbeat。

详细设计：[CANopen](industrial/canopen.md)

## IO-Link | IOLink
单对端传感器/执行器连接，区分 SIO、通信建立、周期过程数据与 ISDU。

详细设计：[IO-Link](industrial/io-link.md)

## HART | Wired HART
有线过程仪表的电流环与 FSK 数字通信可同时存在。先确定外部 modem、本端角色和半双工发送权。

详细设计：[HART](industrial/hart.md)

## SSI-Encoder | SSI | Encoder SSI
绝对编码器的同步串行接口；本条 SSI 专指编码器，不代指处理器厂商的其他 SSI 外设。

详细设计：[SSI-Encoder](industrial/ssi-encoder.md)

## BiSS-C | BiSS C
区分主时钟 MA、从端回传 SLO、位置字段与 CRC。

详细设计：[BiSS-C](industrial/biss-c.md)

## LIN | Local Interconnect Network
单线汽车网络，主节点按调度表发送 header，指定发布者发送 response。

详细设计：[LIN](industrial/lin.md)

## FlexRay
按 cluster 配置处理通信周期、slot 与 A/B 信道。

详细设计：[FlexRay](industrial/flexray.md)

## SENT | SAE J2716
单向脉冲宽度编码，按相邻下降沿的时间间隔解 nibble。

详细设计：[SENT](industrial/sent.md)

## ARINC
航空电子规范族，先取得规范编号、版本和设备 ICD。

详细设计：[ARINC](industrial/arinc.md)

## ARINC429 | ARINC 429 | ARINC-429
单向差分 BPRZ 字传输，按 label 与设备 ICD 解释数据。

详细设计：[ARINC429](industrial/arinc429.md)

## ARINC664P7 | ARINC 664 Part 7 | AFDX
端系统依据虚拟链路配置实现确定性交换以太网传输。

详细设计：[ARINC664P7](industrial/arinc664p7.md)

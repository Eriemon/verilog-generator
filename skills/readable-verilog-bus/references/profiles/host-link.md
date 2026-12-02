# 主机外设、USB 桥接与高速模块
先确认芯片完整料号、已启用模式、FPGA 角色和 IP 配置。连接器、USB 控制器、FTDI 芯片的 FPGA 侧以及 PCIe TLP 接口属于不同边界。[USB-IF 规范库](https://www.usb.org/documents) · [FTDI 芯片数据手册](https://ftdichip.com/document/usb-ic-data-sheets/) · [SNIA QSFP 规范](https://www.snia.org/sff-qsfp-transceiver-solutions)

## USB
选择 Host/Device、速率、传输类型和边界：外部 PHY、控制器端点缓冲或 USB 桥接芯片。Type-C 插座本身不足以决定 USB 数据端口。

详细设计：[USB](host-link/usb.md)

## USB2 | USB2.0 | USB HS
示例为 USB 2.0 高速 ULPI link 侧；另有 FS/LS 或 UTMI 等配置。

详细设计：[USB2](host-link/usb2.md)

## USB3 | USB3.x | SuperSpeed USB
示例为 SuperSpeed Device 已配置 Bulk IN 端点的本地缓冲接口。确认实际代际、lane 与控制器文档。

详细设计：[USB3](host-link/usb3.md)

## USB3.0 | USB 3.0 | SuperSpeed Gen1x1
明确 USB 3.0 的 5 Gbit/s 单 lane SuperSpeed 配置与用户数据口。

详细设计：[USB3.0](host-link/usb3.0.md)

## FT232
选具体后缀后决定 FPGA 面对的 UART、MPSSE 或 FIFO 引脚。

详细设计：[FT232](host-link/ft232.md)

## FT232R | FT232RL | FT232RQ
全速 USB 转 UART，按芯片引脚方向交叉连接 FPGA 侧 TX/RX。

详细设计：[FT232R](host-link/ft232r.md)

## FT232H
单通道高速桥；示例选用 FT245 同步 FIFO，明确时钟、读写和总线换向。

详细设计：[FT232H](host-link/ft232h.md)

## FT2232
双通道系列；按具体料号、A/B 通道和 EEPROM/主机配置选模式。

详细设计：[FT2232](host-link/ft2232.md)

## FT2232D
全速双通道器件，示例采用异步 FIFO；对照模式表确定另一通道用途。

详细设计：[FT2232D](host-link/ft2232d.md)

## FT2232H
高速双通道桥，区分双 UART、MPSSE 与占用共享资源的同步 FIFO 模式。

详细设计：[FT2232H](host-link/ft2232h.md)

## QSFP
四通道可插拔模块形态。先选模块料号、管理规范和承载的实际链路协议。

详细设计：[QSFP](host-link/qsfp.md)

## QSFP+ | QSFP-Plus
示例为四条约 10G 级通道；识别模块、管理和链路启动分别取证。

详细设计：[QSFP+](host-link/qsfp+.md)

## QSFP28
示例为 100GbE 四通道模块；lane 绑定、PCS/FEC、模块管理依具体组合约定。

详细设计：[QSFP28](host-link/qsfp28.md)

## PCIe | PCI Express
明确 Root Complex/Endpoint、代际、lane、BAR 和所用硬核的用户接口。分别验收链路状态和 TLP 提交/完成。

详细设计：[PCIe](host-link/pcie.md)

## SFP
单通道可插拔收发器，先确认光电模块、管理和所承载线路协议。

详细设计：[SFP](host-link/sfp.md)

## SFP+ | SFP-Plus
以 10G 级单 lane 模块为例核对主机电气与 MAC/PCS。

详细设计：[SFP+](host-link/sfp+.md)

## SFP28
25G 级单通道模块；确认对端应用与 FEC 组合。

详细设计：[SFP28](host-link/sfp28.md)

## SRIO | Serial RapidIO | Serial-RapidIO
区分串行物理链路、RapidIO 事务及 IP 用户通道。

详细设计：[SRIO](host-link/srio.md)

## Aurora
选 8B/10B 或 64B/66B、framing 或 streaming、单工或全双工。

详细设计：[Aurora](host-link/aurora.md)

## Aurora-8B10B | Aurora 8B/10B
按 8B/10B 核的 framing/streaming 配置选择结束与字节有效条件。

详细设计：[Aurora-8B10B](host-link/aurora-8b10b.md)

## Aurora-64B66B | Aurora 64B/66B
64B/66B 通道的链路建立、字节通道及流控。

详细设计：[Aurora-64B66B](host-link/aurora-64b66b.md)

## CXL | Compute Express Link
先选规范版本、设备类型与 CXL.io/cache/mem 协议边界。

详细设计：[CXL](host-link/cxl.md)

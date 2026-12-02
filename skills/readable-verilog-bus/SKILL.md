---
name: readable-verilog-bus
description: Define physical and logical interface contracts for RTL and check configured vendor IP ports against generated declarations. Use for protocol selection, signal roles and widths, transfer timing, and bridge boundaries.
---

# 总线与外设接口

读取第三级页面的“位宽与参数”。先分清物理线数、单拍并行数据宽度、单帧/突发长度及派生字段。将固定值或可求值的位数表达式写入本次 spec；参数化端口列默认展开和允许配置，并与用户确认。依赖器件生成配置的 flit/sideband 宽度须取得实际字段表，不猜通用默认值。

**工程端口按所属接口命名。** 使用 `i_<协议>_<功能>`、`o_<协议>_<功能>` 或 `io_<协议>_<功能>`，方向相对当前模块。UART 的并行字节入口是 `i_uart_tx_data`，单比特发送线是 `o_uart_tx_serial`；两个端口的职责在名称中即可区分。接口专用时钟、复位、状态和握手同样带协议标记。多个同协议端点在协议后加用途，例如 `i_uart_console_tx_data`、`i_uart_debug_tx_data`。真正跨接口共用的系统时钟按系统域命名。

查询返回的 `port_prefix` 给出所选协议的工程标记。规范原名如 AWVALID 可用来解释协议；规格端口表、RTL 声明、实例绑定、模型/TB 的信号映射和引脚波形都使用完整工程名。桥接两侧各按实际协议命名，厂商固定端口在包装层显式映射。

按三级读取：本入口选接口族，族页选具体协议或变体，进入该协议独立设计页后再定端口。查询结果的 `reference` 是第三级文件，`detail` 给出正文，`family_reference` 可回到上级。多个端点逐端读取。模块名、端口前缀与极性均按页内示例的角色解释；对端角色、规范版次或板级极性发生变化时，重新确认方向与波形。

例如 [UART 详细设计](references/profiles/serial/uart.md) 包括模块声明、字节侧与串行侧端口表、复位与背压、0x53 的逐位发送图，以及接收错误与恢复。族名 AMBA/AXI 的独立页用于选型，确定具体成员后读取对应端口参考。

先明确两端是谁、所选版本和工作模式、在哪条边界观察事务。用 `python -m verilog_generator bus --protocol <协议>` 选择相关参考；桥接任务重复传两个协议。省略协议列出目录。协议名模糊时先确定具体成员；未收录协议从用户的器件手册或正式规范提取同样的契约。

| 接口族 | 专项参考 |
|---|---|
| 串行帧、板级收发器与器件总线 | [UART、I²C、SPI、RS 系列](references/profiles/serial.md) |
| 以太网数据和 PHY 管理 | [MII、GMII、RGMII、XGMII、SGMII、MDIO](references/profiles/ethernet.md) |
| 片上互连、流、缓存一致性、调试和低功耗 | [AMBA 系列](references/profiles/amba.md) |
| 其他片上和板级接口 | [Wishbone、Avalon、I²S、CAN](references/profiles/other.md) |
| 图像处理和显示/广播链路 | [Video、HDMI、DP、eDP、V-by-One HS、VGA、SDI 及具体制式](references/profiles/video.md) |
| 高速主机与可插拔模块 | [USB、FT232/FT2232 各料号、QSFP 系列、PCIe](references/profiles/host-link.md) |
| 网络、现场总线和工业反馈 | [UDP、TCP、PTP、Modbus 各版本、工业以太网、IO-Link 与编码器](references/profiles/industrial.md) |
| AD/DA 及 DSP | [并行、SPI、源同步 LVDS、JESD204、定点和 I/Q 样本、TDM/PDM](references/profiles/sampling.md) |
| 存储器与块设备 | [Flash/NOR/NAND、DDR2/3/4、HBM、SSD、NVMe、SATA、SDIO、eMMC](references/profiles/storage.md) |
| 片上互连与调试 | [TileLink 子集、PLB、LPC、JTAG、SWD、J-Link](references/profiles/fabric-debug.md) |

摄像头与显示选 MIPI 后进一步指定 CSI-2/DSI 及 D-PHY/C-PHY；并行输入另有 DVP、BT.656、BT.1120。高速笼子/链路可选 SFP 系列、SRIO、Aurora 或 CXL。串行与工业族另收 I3C、PMBus、1-Wire、PS/2、LIN、FlexRay、SENT、ARINC 429/664。IIS 与 CAN FD 分别进入已有 I2S 和 CAN-FD 页。

工业协议先定端点与层次：例如 Modbus TCP 可组合 Modbus-TCP、TCP 与实际 MAC–PHY，明确寄存器映射、字节流定界和物理接线分别由谁负责。转换器设计先确认器件、采样/更新沿、码型、有效位与容器位数、通道和延迟；不能反压的采样源需与网络或 DSP 侧缓冲策略配套确认。见[采样到 UDP 的验收示例](references/adc-to-udp.md)。

项目内原生像素处理级优先采用 [Video 九端口定义](references/profiles/video/video.md)，以同一个像素时钟传递相互对齐的行同步、场同步、VDE 和像素。桥接到外部器件时分别选择两端，例如 `--protocol Video --protocol HDMI`；先定义两端是否能停顿、缓冲与溢出策略。

讨论 HDMI/DP/eDP 板级接口时，先核对谁驱动连接器：FPGA 内置 PHY 还是外置发射芯片。按原理图分别列像素或 IP 用户口、PHY 参考时钟、高速差分对、DDC/AUX/HPD 及器件专用控制。每个 P/N 向量注明代表几对 lane；区分逻辑模块的输入输出方向和 FPGA 封装管脚方向。

把每个接口写入模块规格的 `bus_interfaces`：实例内接口名 name、协议 protocol、角色 role，以及 transfer 描述本端接受或发出一个传输的确切条件。补充所选 revision、clock、signals、options；具体引脚沿、电平、宽度和域仍在 ports 中逐项核对。电气接口说明 RTL 到 I/O 原语、PHY 或外部收发器的边界，电平、电阻、延迟和约束取自目标器件。

在 spec 阶段画出正常、竞争/停顿、异常恢复的有区分度场景；model 按真实事务和拍号记账；generate/edit 按通道分组并落实缓冲、时钟域和复位；verify 从协议对端独立驱动并检查边界；debug 沿首次违规事务追查两端。桥接须定义速率、吞吐、反压能力和无法反压时的满缓冲策略。向 manual 提供已确认的模式、边界、波形与验收证据。资料目录用于确定需要设计和验证什么，具体实现和符合性结论取决于工程的实际配置与测试。

[桥接示例](references/bridge.md)展示 AXI4-Lite 写地址和数据分拍接收、B 通道停顿，以及 SPI 线上只产生一帧之间的关系。

厂商 IP 的端口以本项目生成的 wrapper 或 stub 为准。先记录器件、IP 版本、配置文件、端点角色和接口层次。运行 `python -m verilog_generator bus-ports --top <模块> --veo <模板.veo> <wrapper.v或.sv>`；模板可省略。分别列出板级引脚、时钟与复位、用户接口及可选维护/调试端口。保留 formal 原名、方向和展开位宽，将每个 formal 映射到工程端口、常量或明确留空的输出。未取得配置时，标注待确认字段，向用户索取生成物。封装脚号和电气属性另查原理图与 XDC。

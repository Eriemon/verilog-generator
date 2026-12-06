---
name: readable-verilog-bus
description: Define physical and logical interface contracts for RTL and check configured vendor IP ports against generated declarations. Use for protocol selection, signal roles and widths, transfer timing, and bridge boundaries.
metadata:
  version: "v1.0.5"
---

# 总线与外设接口

## 选定端点

1. 明确两端角色、版本、工作模式及观察边界。运行 `python -m verilog_generator bus --protocol <协议>`；省略协议列目录，桥接任务重复传 `--protocol`。
2. 从接口族下钻到具体协议/变体。返回的 `family_reference` 是族页，`reference` 是独立设计页，`detail` 是正文。仅给出协议族时，先确定实际成员与变体。未收录端点按正式规范或器件手册提取契约。
3. 读协议页“位宽与参数”，区分物理线数、单拍数据宽度、帧/突发长度及派生字段。记录固定位数或可求值表达式、参数默认展开与支持范围；flit/sideband 取实际配置。角色、版本或板级极性变化时重核方向与波形。

## 写入 spec

规格阶段在确定第一个公开端口名前读取协议页；写 RTL 时再次对照确认版端口表。dispatch 的 `bus_contracts.mentioned` 记录目标中的协议名称线索，先核实它确实是本模块端点，再填写 `bus_interfaces`。对 `interface_review` 中的 `suggested_protocol_name` 逐个核对，采用建议或记录既有板级/IP 绑定依据。内部状态与共享时钟按实际职责命名；厂商固定引脚沿用原名。

- **命名**：用返回的 `port_prefix`，按本模块方向命名为 `i_<协议>_<功能>`、`o_<协议>_<功能>` 或 `io_<协议>_<功能>`。同协议的多个端点用用途区分。专用时钟、复位、状态及握手带协议标记，共享系统时钟按域命名。端口表、RTL、实例、模型/TB 和引脚波形共用完整工程名。
- **事务**：每个 `bus_interfaces` 记录 name、protocol、role、transfer；补充 revision、clock、signals、options。ports 逐项注明方向、沿、电平、位宽、时钟域。桥接两侧按所属协议命名，分别确认吞吐、能否反压、满缓冲策略、CDC 和恢复边界。
- **芯片与 IP**：分清应用口、用户 UI、PHY、收发器及封装管脚。记录器件、IP 版本及配置；用 `python -m verilog_generator bus-ports --top <模块> --veo <模板.veo> <wrapper.v或.sv>` 读本工程生成声明，`--veo` 可省略。按板级、时钟复位、用户口、维护/调试分组，将正式名称、方向与展开宽度绑定到工程端口、常量或留空输出。缺配置先索取生成物；管脚、电气属性和约束取自原理图、器件资料和 XDC。

## 按场景协作

- **跨协议或物理层。** 分别记录两侧的逻辑端点、物理连接、时钟、数据边界与流控。对无法停顿的源明确缓冲容量和溢出行为。按实际协议查下方索引。
- **交接**：端点和握手明确后交[规格](../readable-verilog-spec/SKILL.md)画正常、停顿/竞争、异常恢复场景；[模型](../readable-verilog-model/SKILL.md)按接受拍记账，[RTL 实现](../readable-verilog-rtl-implement/SKILL.md)或[编辑](../readable-verilog-edit/SKILL.md)据此实现缓冲、CDC 与通道分组。[验证](../readable-verilog-verify/SKILL.md)独立驱动对端，首次协议违规交[故障定位](../readable-verilog-debug/SKILL.md)，最终接线与验收证据交[手册](../readable-verilog-manual/SKILL.md)。[接口桥接示例](references/bridge.md)

## 接口族索引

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

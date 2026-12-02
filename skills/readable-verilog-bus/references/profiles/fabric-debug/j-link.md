# J-Link 接口设计

## 模块边界

从 FPGA/板卡端描述与探针的连接。按具体探针和接头 pinout 核对 VTref、地、复位、模式和可选 SWO；VTref 用于识别目标逻辑电平。

## 位宽与参数

SWD 基本调试信号两根，JTAG 基本 TAP 四根，各 1 位；10/20 针接头数量不是并行调试数据宽。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_jlink_probe_clk | 输入，1 位 | 包装名，依模式映射 TCK/SWCLK。 |
| io_jlink_mode_data | 双向，1 位 | 本板复用脚在 SWD 时映射 SWDIO，在 JTAG 时按 TMS 方向使用。 |
| i_jlink_reset_n | 输入，1 位 | 仅当探针复位线接目标复位网络时定义，低有效。 |

</div>

## 功能实现

先确定探针支持的目标与模式、线序和参考电压，再进入 [JTAG](jtag.md) 或 [SWD](swd.md) 核对时序。不要把连接器电源脚一概当目标供电源。

## 输入组合与预期效果

- 同一复用插座切换 SWD/JTAG 后，按所选模式核对驱动方向；目标断电时检查 VTref 和探针识别状态。

参考：[SEGGER 20-pin 接头](https://kb.segger.com/20-pin_J-Link_Connector) · [VTref 定义](https://kb.segger.com/VTref)。

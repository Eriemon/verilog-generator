# JTAG 接口设计

## 模块边界

示例 jtag_user_tap 处于 target 方向；使用芯片硬 TAP 时通过厂商 USER/BSCAN 原语接设计寄存器，避免再次占用专用引脚。

## 位宽与参数

TCK、TMS、TDI、TDO 各 1 位，TRST# 可选；IR 长度与 DR 长度依器件和所选指令，链上各 TAP 长度分别记录。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_jtag_tck / i_jtag_tms / i_jtag_tdi | 输入，各 1 位 | TCK 上升沿采样状态选择与串行数据。 |
| o_jtag_tdo | 输出，1 位 | 按移位时序在下降沿侧准备下一位，链外驱动使能依 TAP 状态。 |

</div>

## 功能实现

区分 Capture、Shift 与 Update；移位影子寄存器只在 Update 时提交到功能域，多位跨域应原子同步。

## 输入组合与预期效果

- TMS 连续五个上升沿为 1 可使 TAP 回到 Test-Logic-Reset；Shift-DR 的最后一位与退出状态选择同沿，不能漏掉。

参考：[AMD FPGA JTAG 引脚定义](https://docs.amd.com/r/en-US/ug570-ultrascale-configuration/Pin-Descriptions)。

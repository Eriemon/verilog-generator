# Modbus-ASCII 接口设计

## 模块边界

示例 modbus_ascii_decoder 位于 UART 字符层和共享 PDU 处理层之间。约定串口设置及字符间超时。

## 位宽与参数

UART 字符承载 ASCII；每两个十六进制字符译为 8 位二进制值。LRC 一字节以两个字符表示。命令、地址和寄存器字段与所选 PDU 对应。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_modbus_ascii_char / i_modbus_ascii_char_valid | 输入，8/1 位 | 本地零扩展字符，上升沿 valid 高接收。 |
| o_modbus_ascii_pdu_byte / o_modbus_ascii_frame_ok | 输出，8/1 位 | 只提交解码校验通过的请求，frame_ok 为本地完成脉冲。 |

</div>

## 功能实现

识别冒号开头与 CR LF 结尾，对译码后的地址和 PDU 求八位和的负值作为 LRC。非法字符、奇数个半字节或 LRC 失败时丢弃候选帧。

## 输入组合与预期效果

- 同一请求使用 ASCII 字符串 :010300000002FA 后跟 CR LF。LRC=FA，解码后的站号为 01。
- 只有 CR 未收到 LF 时不能宣布完整帧。

参考：[Modbus Organization 应用、串行与 TCP 规范](https://www.modbus.org/modbus-specifications)。

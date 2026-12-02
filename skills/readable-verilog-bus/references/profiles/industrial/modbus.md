# Modbus 接口设计

## 模块边界

示例 modbus_register_server 在已校验 PDU 与应用寄存器之间工作。明确客户端/服务端、地址范围、权限、多寄存器一致性及异常响应。

## 位宽与参数

功能码 8 位，线上的寄存器起始地址与单个 holding/input register 各 16 位；coil 是单比特，按功能码要求打包。多寄存器组成 32 位量时另定 word 顺序。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_modbus_function / i_modbus_address / i_modbus_quantity | 输入，8/16/16 位 | 例为已解析的读寄存器请求，地址按报文零基偏移。 |
| o_modbus_reg_data / o_modbus_exception | 输出，16/8 位 | 正常返回寄存器值或异常码。 |
| i_modbus_request_valid / o_modbus_request_ready | 入/出，各 1 位 | 本地握手锁存整笔请求。 |

</div>

## 功能实现

区分文档里的 4xxxx 编号与报文地址。先校验数量、范围和权限再提交副作用；定义多个寄存器是否来自同一采样快照。

## 输入组合与预期效果

- 功能码 03、起始 0000、数量 0002，若两值为 1234、ABCD，响应 PDU 为 03 04 12 34 AB CD。
- 非法地址示例返回 83 02，不用全零数据代替异常。

参考：[Modbus Organization 应用、串行与 TCP 规范](https://www.modbus.org/modbus-specifications)。

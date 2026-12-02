# Modbus-RTU 接口设计

## 模块边界

示例 modbus_rtu_server 接 UART 字节流，板侧常由 RS-485 收发器完成电气转换。确认波特率、校验、停止位、站号及半双工轮转。

## 位宽与参数

站号和功能码各 8 位，CRC16 占 2 字节、低字节先传；寄存器字段高字节先传。定时用完整字符长度换算，不高于 19200 bit/s 时按字符时间计算 t1.5/t3.5；高于 19200 bit/s 时规范推荐 750 µs 与 1.750 ms。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_modbus_rtu_rx_byte / i_modbus_rtu_rx_valid | 输入，8/1 位 | 每个已完成 UART 字符给一拍高。 |
| i_modbus_rtu_char_error | 输入，1 位 | 字符奇偶/帧错使当前候选帧失效。 |
| o_modbus_rtu_tx_byte / o_modbus_rtu_tx_valid | 输出，8/1 位 | 应答按地址、PDU、CRC 依次发送，发送结束另取串行器完成。 |

</div>

## 功能实现

按 t1.5/t3.5 和所选速率处理间隔；CRC 初值 FFFF，按反射多项式 A001 逐字节更新。收到完整合格帧后再访问寄存器。广播写按串行规则处理且不发应答。

## 输入组合与预期效果

- 01 03 00 00 00 02 的 CRC 在线顺序为 C4 0B；调换 CRC 字节或帧中断开超时，禁止寄存器访问。
- 两帧之间满足规定静默时分别交付；TX FIFO 空后仍要等最后停止位结束再释放 RS-485 驱动。

参考：[Modbus Organization 应用、串行与 TCP 规范](https://www.modbus.org/modbus-specifications)。

# Modbus-TCP 接口设计

## 模块边界

示例 modbus_tcp_server 接已建立的 TCP 连接。MBAP 和共享 Modbus PDU 在 FPGA 或软核实现；网络栈承担重传与重排。

## 位宽与参数

MBAP 为 7 字节：Transaction ID、Protocol ID、Length 各 16 位，Unit ID 为 8 位。Length 从 Unit ID 开始计数。示例本地数据口 8 位，端口默认 502 可配置。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_modbus_tcp_byte / i_modbus_tcp_valid / o_modbus_tcp_ready | 入/入/出，8/1/1 位 | 上升沿握手消费一字节。 |
| o_modbus_tcp_transaction_id / o_modbus_tcp_unit_id | 输出，16/8 位 | 同一请求执行和应答期间保持对应关系。 |

</div>

## 功能实现

先收头再按 Length 收齐 ADU；Protocol ID=0 表示 Modbus。处理跨 TCP 段及同段多 ADU。没有 RTU 尾部 CRC。

## 输入组合与预期效果

- 12 34 00 00 00 06 01 03 00 00 00 02 是完整请求；在前 5 字节后断开本次本地传输，须等齐再提交。
- 同一连接连续两笔使用不同 Transaction ID，应答分别带回原 ID。

参考：[Modbus Organization 应用、串行与 TCP 规范](https://www.modbus.org/modbus-specifications)。

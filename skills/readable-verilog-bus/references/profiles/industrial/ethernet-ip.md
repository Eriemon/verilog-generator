# EtherNet-IP 接口设计

## 模块边界

示例 ethernet_ip_adapter 在 CIP 栈的 Assembly 对象侧提供 FPGA 过程数据。常见显式消息经 TCP，隐式 I/O 经 UDP；连接、超时和所有权依配置确认。

## 位宽与参数

O→T 和 T→O 的字节数分别来自连接参数；例为 4 与 8 字节。RPI 是请求包间隔，不是 FPGA 用户总线宽度或 ready 周期。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_ethernet_ip_connection_ok / i_ethernet_ip_o2t_valid | 输入，各 1 位 | 连接状态和本次有效更新分别处理。 |
| i_ethernet_ip_o2t_data / o_ethernet_ip_t2o_data | 入 32 位/出 64 位 | 原点设备发来的数据与回传数据分向映射。 |

</div>

## 功能实现

按连接绑定 Assembly 实例和数据长度，区分仅监听与拥有输出权限的连接。配置访问和周期 I/O 不共用一套“每包更新”假设。

## 输入组合与预期效果

- 显式读属性不应触发一次新的 O→T 控制命令；丢失周期 I/O 达到配置的连接超时后报告无效。

参考：[ODVA EtherNet/IP 开发指南](https://www.odva.org/wp-content/uploads/2020/05/PUB00213R0_EtherNetIP_Developers_Guide.pdf)。

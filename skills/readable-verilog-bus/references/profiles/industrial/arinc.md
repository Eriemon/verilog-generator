# ARINC 接口设计

## 模块边界

可选择单向设备字总线 [ARINC 429](arinc429.md)，也可选择确定性交换以太网 [ARINC 664 Part 7](arinc664p7.md)。两者不共享物理端口或相同的时间模型。

## 位宽与参数

429 为 32 位字；664 Part 7 使用以太网帧及虚拟链路参数。消息载荷、刷新率和单位由接口控制文件定义。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| 429 收发端 | 每物理通道单向差分 | 核对发送/接收方向、线收发器及字格式。 |
| 664 端系统 | 以太网 MAC/PHY 加应用消息端口 | 选择 VL、冗余网络和调度参数。 |

</div>

## 功能实现

将接口控制文件中的字段、有效性与刷新时限绑定到选定协议。普通功能仿真只说明所测 RTL 行为。

## 输入组合与预期效果

- 需求只写 ARINC 时先确认是 label/SSM 字传输还是通过 VL 收发网络消息，再选择下面的具体参考。

参考：[Holt ARINC 429 器件](https://holtic.com/hi-3593) · [SAE ARINC 664 Part 7A](https://saemobilus.sae.org/standards/arinc664p7a-664p7a-aircraft-data-network-part-7a-avionics-deterministic-switched-ethernet-network)。

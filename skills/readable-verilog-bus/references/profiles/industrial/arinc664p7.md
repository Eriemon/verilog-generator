# ARINC664P7 接口设计

## 模块边界

示例 arinc664p7_end_system_adapter 在已配置的端系统和应用之间交付消息。按具体版次、ICD 和网络配置确认 VL、最大帧、带宽分配间隔 BAG 和冗余。

## 位宽与参数

示例本地 payload 32 位、字节有效 4 位。A/B 冗余以太网链路独立，其速率、物理连接和应用端口宽度分别记录。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_arinc664p7_msg_valid / o_arinc664p7_msg_ready / i_arinc664p7_payload | 入/出/入，1/1/32 位 | 本地握手只表示进入 VL 队列。 |
| o_arinc664p7_delivery_valid / o_arinc664p7_network_status | 输出，1 位/示例 2 位 | 应用交付与两网健康状态分别报告。 |

</div>

## 功能实现

每个 VL 独立整形与记账，接收侧按配置验证序号、完整性和冗余消重；不能等同于普通 UDP 收发器。

## 输入组合与预期效果

- 同一消息由 A、B 两网先后到达时只向应用提交一次；第二条 VL 的到达不能推进第一条 VL 的序号。

参考：[SAE ARINC 664 Part 7A](https://saemobilus.sae.org/standards/arinc664p7a-664p7a-aircraft-data-network-part-7a-avionics-deterministic-switched-ethernet-network)。

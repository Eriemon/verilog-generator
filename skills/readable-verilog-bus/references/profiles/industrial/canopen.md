# CANopen 接口设计

## 模块边界

示例 canopen_process_node 采用 Classical CANopen/CiA 301；CAN FD 或 CANopen FD 需要另定通信 profile。对象字典是数据来源。

## 位宽与参数

对象索引 16 位、子索引 8 位；经典 CAN 的 PDO 载荷至多 8 字节。示例将两个 16 位对象映射为 4 字节；字节序按对象类型定义。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_canopen_rpdo_valid / i_canopen_rpdo_data | 入 1 位/入 32 位 | 本例已解码的接收 PDO 更新。 |
| o_canopen_tpdo_request / o_canopen_tpdo_data | 出 1 位/出 32 位 | 按事件或同步传输类型提交映射对象的快照。 |

</div>

## 功能实现

确认 node-ID、COB-ID、映射和传输类型。NMT 状态决定哪些服务可用；心跳监视与业务 PDO 计数分别维护。

## 输入组合与预期效果

- 在规定的同步 PDO 模式下改变两个对象，按 SYNC 边界生成一致快照；heartbeat 仍到而某业务 PDO 不更新时，分开报告两类状态。

参考：[CiA PDO 协议](https://can-cia.org/can-knowledge/pdo-protocol-1) · [CiA 错误控制与心跳](https://www.can-cia.org/can-knowledge/error-control-protocols-1)。

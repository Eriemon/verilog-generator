# AXI5-Stream 接口设计

## 模块边界

示例 `axis5_stream_endpoint` 采用指定的 Stream Issue。普通数据边界见 [AXI-Stream](axi-stream.md)；协商唤醒和保护等可选能力。

## 位宽与参数

示例 `C_DATA_WIDTH=64` 位（本端可选 32/64/128），启用的字节限定信号各为 `C_DATA_WIDTH/8` 位；TWAKEUP、TVALID、TREADY 各固定 1 位。旁带宽度需与 profile 一同确认。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| o_axis_tvalid / i_axis_tready / o_axis_tdata | 出/入/出，1/1/`C_DATA_WIDTH` 位 | 上升沿同时有效才传输。 |
| o_axis_twakeup | 可选输出，1 位 | 配置该字段时指示发送端活动需求，时序依所选规范。 |

</div>

## 功能实现

区分唤醒与传输发生；把可选边带与每笔实际传输关联，避免扩展缺省取值改变数据流。

## 输入组合与预期效果

- 先仅提出唤醒，再提出第一拍有效数据：唤醒单独出现不计数；READY 停顿期间数据保持到首个接受沿。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。

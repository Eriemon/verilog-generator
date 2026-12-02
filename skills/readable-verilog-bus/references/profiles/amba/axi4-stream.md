# AXI4-Stream 接口设计

## 模块边界

示例 `axis4_packet_source` 为包发送端。基础字段见 [AXI-Stream](axi-stream.md)；本例为 source，明确下游可反压。

## 位宽与参数

本例 `C_DATA_WIDTH=32`（支持 32/64），TDATA 的第 k 个字节对应 TKEEP[k]、TSTRB[k]，两者均为 `C_DATA_WIDTH/8` 位。64 位配置每拍八个字节，尾拍仅低三字节有效时 TKEEP=8'h07。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| o_axis_tvalid / i_axis_tready | 输出/输入，各 1 位 | 停顿时 TVALID 保持高。 |
| o_axis_tdata / o_axis_tkeep / o_axis_tlast | 输出，`C_DATA_WIDTH`/(`C_DATA_WIDTH/8`)/1 位 | 等待期间所有有效载荷字段保持，TKEEP 标识保留字节。 |
| o_axis_tstrb | 可选输出，(`C_DATA_WIDTH/8`) | 与 TKEEP 一起区分数据字节与位置字节，按应用约定配置。 |

</div>

## 功能实现

从待发队列取数时保持输出槽，直到接受后才释放；能否同拍换入下一拍由队列接口决定。

## 输入组合与预期效果

- 单拍包在 READY=0 时出现，随后 READY=1：只能有一次 TLAST 握手，下一包可紧接但不可覆盖未收的拍。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。

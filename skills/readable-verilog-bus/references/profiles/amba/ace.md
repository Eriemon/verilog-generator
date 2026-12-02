# ACE 接口设计

## 模块边界

示例 `ace_cache_manager` 为带缓存的一致性管理端。选择域、缓存行大小、允许的 snoop 类型和读写通道属性；普通存储器映射通道另见 [AXI](axi.md)。

## 位宽与参数

本例 `C_ADDR_WIDTH=40`、`C_DATA_WIDTH=64`，连接对端如更换位宽需同时更改地址/缓存行拍数。ACADDR 为地址宽，CRRESP 固定 5 位，CDDATA 为数据宽。例：64 字节行、64 位数据，每行 8 拍。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| i_ace_acvalid / o_ace_acready / i_ace_acaddr | 入/出/入，1/1/`C_ADDR_WIDTH` 位 | 接收 snoop 地址。 |
| o_ace_crvalid / i_ace_crready / o_ace_crresp | 出/入/出，1 / 1 / 5 位 | 报告缓存行状态和是否转移数据。 |
| o_ace_cdvalid / i_ace_cdready / o_ace_cddata / o_ace_cdlast | 出/入/出/出，1/1/`C_DATA_WIDTH`/1 位 | 按需回传 snoop 数据并标记末拍。 |

</div>

## 功能实现

用缓存行状态、请求类型和实际接收事件生成响应；涉及脏数据时保持数据直到完整交付。

## 输入组合与预期效果

- 脏行命中需返回数据的 snoop，停顿 CD：CR 响应的承诺与后续数据一致，末拍仅在握手时完成。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。

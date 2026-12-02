# AXI-Stream 接口设计

## 模块边界

示例 `axis_packet_sink` 为包数据接收端。数据以字节 lane 组织；例取 32 位、TKEEP 和 TLAST 有效。

## 位宽与参数

本例字节宽 8 位，`C_DATA_WIDTH=32`，支持 32/64 位；TKEEP 每字节一位。若实施可选标识，示例取 `C_ID_WIDTH=4`、`C_DEST_WIDTH=2`、`C_USER_WIDTH=1`，均为正整数并匹配对端；禁用时省略字段。TLAST、VALID、READY 固定 1 位。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| i_axis_aclk / i_axis_areset_n | 输入，各 1 位 | 时钟上升沿判定事务，复位低有效。 |
| i_axis_tvalid / o_axis_tready | 输入/输出，各 1 位 | 同高接受一拍；源不能等 READY 才提出 VALID。 |
| i_axis_tdata / i_axis_tkeep / i_axis_tlast | 输入，`C_DATA_WIDTH` / (`C_DATA_WIDTH/8`) / 1 位 | KEEP 位对应有效字节，LAST 随当前拍标识包尾。 |
| i_axis_tid / i_axis_tdest / i_axis_tuser | 可选输入，`C_ID_WIDTH` / `C_DEST_WIDTH` / `C_USER_WIDTH` 位 | 流身份、路由和用户信息与载荷同时保持。 |

</div>

## 功能实现

仅在握手沿累加允许的字节并结算包长，侧带字段与数据使用同一使能。

## 输入组合与预期效果

- 末拍 TKEEP=0011、TLAST=1、TREADY 连低两拍：不加字节且保持末拍；首次握手时加两个字节并结束一次包。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。

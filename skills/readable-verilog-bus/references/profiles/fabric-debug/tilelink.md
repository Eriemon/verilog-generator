# TileLink 接口设计

## 模块边界

示例 tilelink_manager 面向片上 client。先确定 address set、支持操作、beatBytes、source/sink ID 空间及缓存权限。

## 位宽与参数

例 beatBytes=8，对应 64 位 data 与 8 位 mask；size 表示传输字节数的 log2。A/D 为基本请求/应答，一致性另用 B/C/E。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_tilelink_a_valid / o_tilelink_a_ready | 入/出，各 1 位 | 在采样沿双高接收 A 通道一拍。 |
| o_tilelink_d_valid / i_tilelink_d_ready | 出/入，各 1 位 | D 通道单独接受，按 source 关联请求。 |

</div>

## 功能实现

采用具体子集页，并记录访问尺寸、对齐、错误与顺序约束。不能将 AXI 的 AW/W 双通道配对机制照搬到 TileLink。

## 输入组合与预期效果

- 同一管理端收到两个不同 source 的请求，返回时保留 source 身份；D 侧等待不得重复执行已接受写操作。

参考：[SiFive TileLink 1.8.1 规范](https://www.starfivetech.com/uploads/tilelink_spec_1.8.1.pdf) · [OpenTitan TL-UL](https://opentitan.org/book/hw/ip/tlul/)。

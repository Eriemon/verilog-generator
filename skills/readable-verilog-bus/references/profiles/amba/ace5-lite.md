# ACE5-Lite 接口设计

## 模块边界

示例 `ace5_lite_io_port` 为 I/O 一致性管理端。先确定 Lite profile 与 Issue，再记录对端实际支持的读写属性及扩展。

## 位宽与参数

本例 ARDOMAIN=2 位、ARSNOOP=4 位，读返回总线 `C_DATA_WIDTH=64` 位；128 位配置下 RDATA 展开为 [127:0]。VALID/READY 各 1 位；端点未启用的扩展字段单独记录。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| o_ace_lite_arvalid / o_ace_lite_ardomain / o_ace_lite_arsnoop | 输出，1 / 2 / 4 位 | 读地址握手时属性和目标地址同时生效。 |
| i_ace_lite_rvalid / o_ace_lite_rready / i_ace_lite_rdata | 入/出/入，1/1/`C_DATA_WIDTH` 位 | 返回被接受的拍按原事务匹配。 |

</div>

## 功能实现

对照 [ACE-Lite](ace-lite.md) 检查数据新鲜度与域属性；区分实际实现支持的扩展和普通非一致性事务。

## 输入组合与预期效果

- 相同地址分别以允许的一致性读和普通读访问：只对前者按规范检查缓存参与和新值可见性；停顿 R 时均保持载荷。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。

# eMMC 接口设计

## 模块边界

示例 emmc_host 为主机；命令、数据阶段和忙指示均在设备对外接口处理。

## 位宽与参数

CLK/CMD 各 1 位；DAT 支持的 1/4/8 位模式由设备与主机决定。HS400 用 8 位 DDR，HS400 的 DS 是设备在数据读出时送给主机的选通，写方向另按器件与主机时序。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| o_emmc_clk / io_emmc_cmd / io_emmc_dat | 出/双向/双向，1/1/C_LANES 位 | 命令响应及读写阶段分别控制驱动方向。 |
| i_emmc_ds / o_emmc_reset_n | 入/出，各 1 位 | DS 用于相应高速接收，复位脚按设备实际接线启用。 |

</div>

## 功能实现

先以兼容模式识别设备，再按顺序切换宽度、高速模式和调谐；确认 DAT0 忙、写保护及缓存刷新条件。

## 输入组合与预期效果

- 8 位读写用各位不同的图样检测 lane 互换；写数据结束后 DAT0 仍忙时不报告可执行下一笔普通访问。

参考：[Kingston eMMC 器件资料](https://www.kingston.com/en/embedded/emmc-embedded-flash)。

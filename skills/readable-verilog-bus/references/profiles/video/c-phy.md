# C-PHY 接口设计

## 模块边界

示例 cphy_rx_wrapper 对接专用 C-PHY 接收核。选定版本和编码模式，按板级顺序记录 A/B/C 三根线。

## 位宽与参数

本例一个 trio 是三根导线，不是三对差分线。在经典 6-wirestate 模式每 7 个符号传 16 位；核侧并口可同时交付多组。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_cphy_a / i_cphy_b / i_cphy_c | 输入，各 C_TRIOS 位 | 每个相同索引组成一个 trio。 |
| o_cphy_word / o_cphy_locked | 出示例 16 位/出 1 位 | 按核用户时钟及其有效信号交付恢复数据；锁定是单独状态。 |

</div>

## 功能实现

先确认 trio 排列、速率、字边界和跨 trio 合并，CSI-2/DSI 的包解析留在协议层。

## 输入组合与预期效果

- 一组三根线交换顺序时按器件支持的 remap 或约束更正；锁定后用已知包头检查字节次序。

参考：[MIPI C-PHY](https://www.mipi.org/specifications/c-phy)。

# D-PHY 接口设计

## 模块边界

示例 dphy_camera_rx 为经典转发时钟模式接收端。P/N 引脚在 HS 和 LP 状态下语义不同，应通过支持的 PHY 或专用 I/O 实现。

## 位宽与参数

例 2 条数据 lane，P/N 各 2 位，另有 1 对时钟。核侧若每 lane 每拍解串 8 位，则并口 16 位；新版本其它时钟模式另定。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_dphy_clk_p / i_dphy_clk_n | 输入，各 1 位 | 本例转发时钟差分对。 |
| i_dphy_data_p / i_dphy_data_n | 输入，各 2 位 | 接收方向 HS 数据 lane。 |
| o_dphy_rx_bytes / o_dphy_rx_valid | 出 16 位/出 1 位 | 本地 PHY 用户域完成字节对齐后提交。 |

</div>

## 功能实现

分别验证 LP 状态转换、进入 HS、同步与返回 stop state；支持 BTA 的端口另列方向控制。

## 输入组合与预期效果

- 从 LP 空闲进入一次 HS burst：同步完成前无有效数据，退出 HS 后不重复提交最后字节。

参考：[MIPI D-PHY](https://www.mipi.org/specifications/d-phy)。

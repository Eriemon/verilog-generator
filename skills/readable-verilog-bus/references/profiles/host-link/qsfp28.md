# QSFP28 接口设计

## 模块边界

示例 `qsfp28_100g_port` 采用 100GBASE-R 模块。确认铜缆/光模块、lane 对应、是否聚合以及实际 PCS/FEC 模式。

## 位宽与参数

示例四条约 25.78125 GBd 的 NRZ lane；每方向 4 对差分信号。4×25GbE breakout 与单个 100GbE 端口的用户接口、对齐要求和状态数量不同。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_qsfp_lane_block_lock / i_qsfp_lane_aligned | 输入，4/1 位 | 本地 PCS 状态，高有效，按管理时钟同步采样。 |
| i_qsfp_fec_ok / i_qsfp_module_ready | 输入，各 1 位 | 前者仅在所选模式启用并定义该状态时使用。 |
| o_qsfp_link_up | 输出，1 位 | 示例 100G 聚合口允许业务的状态。 |

</div>

## 功能实现

在器件 GT/硬核配置中记录协议、时钟与映射，分别监测失锁、对齐和纠错状态。高速引脚与管理口见 [QSFP](qsfp.md)。

## 输入组合与预期效果

- 四 lane 已锁但尚未对齐，禁止宣告聚合链路 up。
- 稳定业务中注入可纠正与不可纠正错误，按实际 FEC 报告与业务层计数区分；板级眼图另需测量。

参考：[SNIA SFF 规范目录](https://www.snia.org/sff/specifications2)。

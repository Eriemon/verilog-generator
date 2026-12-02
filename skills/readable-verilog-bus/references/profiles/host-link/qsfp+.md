# QSFP+ 接口设计

## 模块边界

示例 `qsfp_40g_wrapper` 采用 40GbE 四通道模块。先确认是 40G 聚合、4×10G breakout 还是其他模块应用，核对光模块/铜缆与 FEC 配置。

## 位宽与参数

40GBASE-R 示例每 lane 10.3125 GBd NRZ，四对 TX、四对 RX；不能把四条 lane 的串行线速当用户并行数据时钟。示例管理侧信号 1 位，MAC 数据宽从配置取得。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_qsfp_modprs_n / o_qsfp_lpmode | 入/出，各 1 位 | 存在低有效，按模块功耗等级执行上电策略。 |
| i_qsfp_lane_lock / i_qsfp_pcs_aligned | 输入，4/1 位 | 包装层已同步状态；每 lane 锁定和绑定 PCS 对齐分别判断。 |
| o_qsfp_port_up | 输出，1 位 | 本例 40G 聚合口在管理和 PCS 条件都满足后为高。 |

</div>

## 功能实现

对照 [QSFP 管理入口](qsfp.md) 执行插拔和识别，聚合模式检查 lane 对齐；breakout 模式逐端口记录状态与计数。

## 输入组合与预期效果

- lane_lock=1111 而 pcs_aligned=0：聚合 port_up 保持 0。
- 插拔后重读模块标识并重新配置，不沿用上一个模块的速率。

参考：[SNIA SFF-8679](https://members.snia.org/document/dl/25969) · [SFF-8636](https://members.snia.org/document/dl/26712)。

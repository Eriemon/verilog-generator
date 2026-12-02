# LIN 接口设计

## 模块边界

示例 lin_node_port 对接外部 LIN 收发器的 TXD/RXD；确认节点角色、波特率、帧 ID、发布者与 checksum 模式。

## 位宽与参数

逻辑 TX/RX 各 1 位；未保护 ID 6 位，PID=6 位 ID+2 位保护，数据 1–8 字节，checksum 8 位。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| o_lin_txd / i_lin_rxd | 输出/输入，各 1 位 | 本例 0 对应 dominant、1 对应 recessive，按收发器真值表复核。 |
| o_lin_pid / o_lin_frame_valid | 出 8 位/出 1 位 | 完整应答通过约定校验后提交。 |

</div>

## 功能实现

区分 break、delimiter、同步字 0x55 和 PID。增强校验通常覆盖 PID 与数据，经典校验只覆盖数据；诊断 ID 按规范使用经典校验。

## 输入组合与预期效果

- ID=0x12 时 PID=0x92；翻转其一个保护位应拒绝 header。应答超时与 checksum 错分别记录。

参考：[LIN 2.2A 规范](https://community.nxp.com/pwmxy87654/attachments/pwmxy87654/16-bit/18786/3/LIN_Specification_Package_2.2A.pdf)。

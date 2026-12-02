# FlexRay 接口设计

## 模块边界

示例 flexray_message_buffer 接通信控制器的应用侧，外部收发器和精确同步由控制器子系统负责。

## 位宽与参数

A/B 为两条可选物理通信通道；示例 frame ID 为 11 位，cycle count 为 6 位。payload length 按 2 字节 word 计数，最大值由协议与 cluster 配置共同限定。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_flexray_cycle / i_flexray_slot_id | 输入，6/11 位 | 本地控制器报告的周期与当前槽身份。 |
| o_flexray_tx_commit / i_flexray_rx_valid | 出/入，各 1 位 | 缓冲提交与实际槽内发送分开。 |
| i_flexray_rx_data | 输入，示例 32 位 | 本地消息缓冲字，按相应帧长度取数。 |

</div>

## 功能实现

静态段按静态时槽调度，动态段按 minislot 机制推进。核对 channel mask、cycle filter 及启动同步状态。

## 输入组合与预期效果

- 为 A/B 冗余配置同一帧时按应用规则去重；错过静态槽的缓冲提交不得被记录为该周期已发。

参考：[NXP FlexRay 控制器手册](https://www.nxp.com/docs/en/data-sheet/MFR4200.pdf)。

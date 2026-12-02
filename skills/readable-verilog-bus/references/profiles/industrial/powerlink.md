# POWERLINK 接口设计

## 模块边界

示例 powerlink_cn_adapter 接已配置的 POWERLINK CN 协议栈或控制器。PHY 引脚按实际 MII/RMII 等另列；节点状态、周期调度与应用数据更新是不同层次。

## 位宽与参数

例为 4 字节主站命令与 8 字节节点反馈，本地接口宽 32/64 位。周期长度、PDO 大小、响应等待和同步事件依网络配置。

## 端口与采样

<div align="center">

| 示例信号 | 方向与位宽 | 功能及采样条件 |
|:---:|:---:|:---:|
| i_powerlink_soc / i_powerlink_operational | 输入，各 1 位 | 本例为栈产生的周期事件和运行状态，已同步进用户时钟域。 |
| i_powerlink_command / i_powerlink_command_valid | 入 32/1 位 | 接受本节点的有效过程数据时更新影子缓冲。 |
| o_powerlink_feedback / o_powerlink_commit | 出 64/1 位 | 原子提交一份供栈发送的反馈快照。 |

</div>

## 功能实现

经典轮询周期以 SoC 标志开始，等时段由 MN 发 PReq、CN 发 PRes；SoA/ASnd 用于异步通信。确认是否启用扩展调度，区分周期已到和数据新鲜。

## 输入组合与预期效果

- 收到 SoC 但未收到本节点有效 PReq 时，不误更新应用命令；异步诊断 ASnd 不能额外触发一次 PDO 提交。

参考：[EPSG DS 301 通信规范](https://www.br-automation.com/downloads_br_productcatalogue/assets/EPSG_301_V-1-5-1_DS-c710608e.pdf)。

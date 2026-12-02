# SFP+ 接口设计

## 模块边界

示例 sfp_10g_link 使用 10GBASE-R 模块。若装的是 Fibre Channel 或铜模块，改按其应用配置。

## 位宽与参数

10GBASE-R 示例线速 10.3125 GBd、每方向一对 NRZ 差分；MAC 数据口宽与时钟依硬核。常见 64 位 XGMII 客户口有 8 个控制位。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_sfp_block_lock / i_sfp_los | 输入，各 1 位 | 分别来自 PCS 和模块；进入管理域前同步。 |
| o_sfp_tx_disable / o_sfp_link_up | 输出，各 1 位 | 分别控制激光禁用与本地业务就绪。 |

</div>

## 功能实现

管脚见 [SFP](sfp.md)。记录板级参考时钟、复位释放、PCS 锁定和模块告警的次序。

## 输入组合与预期效果

- 清除 LOS 但 PCS 未取得 block lock，link_up 保持低；稳定后用帧计数和错误计数区分数据层故障。

参考：[SNIA SFF-8472 模块管理接口](https://members.snia.org/document/dl/25916)。

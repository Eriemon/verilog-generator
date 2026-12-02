# SFP 接口设计

## 模块边界

示例 sfp_cage_port 管理单个笼子。选择实际模块的速率、波长或铜缆、诊断能力及主机协议。

## 位宽与参数

每方向 1 对高速差分线；TX_DISABLE、TX_FAULT、LOS、存在指示各 1 位，具体引脚以料号为准。管理 SDA/SCL 是独立开漏总线。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| o_sfp_tx_p / o_sfp_tx_n / i_sfp_rx_p / i_sfp_rx_n | 出/出/入/入，各 1 位 | 经 GT 与模块 TD/RD 差分对相连。 |
| o_sfp_tx_disable / i_sfp_los / i_sfp_tx_fault | 出/入/入，各 1 位 | 典型高禁发、高丢光、高发送故障。 |
| io_sfp_sda / io_sfp_scl | 双向，各 1 位 | 按管理总线电气约定释放并回读。 |

</div>

## 功能实现

先确认模块在位并读识别信息，再按所选 PCS/速率启用。管理可访问、光信号存在、链路同步为不同状态。

## 输入组合与预期效果

- 在位且 EEPROM 可读但 LOS=1：能报告模块身份，不能报告业务链路有效。

参考：[SNIA SFF-8472 模块管理接口](https://members.snia.org/document/dl/25916)。

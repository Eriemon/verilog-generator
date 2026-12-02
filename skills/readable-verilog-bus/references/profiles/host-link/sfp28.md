# SFP28 接口设计

## 模块边界

示例 sfp_25g_endpoint 使用 25GbE 光模块；速率、FEC 与模块主机接口必须和对端一致。

## 位宽与参数

25GBASE-R 示例每方向一对约 25.78125 GBd NRZ；不是 QSFP28 的四 lane。用户并口位数由 MAC/PCS 配置给出。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_sfp_module_present_n / i_sfp_rx_los | 输入，各 1 位 | 本板存在低有效，丢光高有效。 |
| i_sfp_pcs_ready / o_sfp_port_up | 入/出，各 1 位 | 本地综合模块状态、PCS 及启用的 FEC 状态后才允许业务。 |

</div>

## 功能实现

管理口依模块声明选择相应映射。分别验证速度选择、插拔重建与纠错模式，不从封装名推断流量协议。

## 输入组合与预期效果

- 模块在位及光信号正常但 FEC 配置不匹配：不得只根据 LOS 宣告成功，检查两端配置和 PCS 状态。

参考：[SNIA SFF-8472 模块管理接口](https://members.snia.org/document/dl/25916)。

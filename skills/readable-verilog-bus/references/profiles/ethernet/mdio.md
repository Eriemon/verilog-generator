# MDIO 接口设计

## 模块边界

示例 `mdio_manager` 管理外部 PHY。明确 Clause 22/45 与前导码策略；以下示例为 Clause 22 读。

## 位宽与参数

MDC、双向 MDIO 及逻辑侧 data/oe/readback 各 1 位。Clause 22 的 PHY 和寄存器地址各 5 位，数据固定 16 位；Clause 45 端口地址和设备地址各 5 位，寄存器地址通过 16 位地址字段传送。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| o_mdio_mdc | 输出，1 位 | 管理时钟，频率与采样/建立时间取 PHY 规格。 |
| o_mdio_data / o_mdio_oe / i_mdio_pin | 输出/输出/输入，各 1 位 | OE=1 驱动，OE=0 释放；在读周转阶段释放并读取 PHY 实际驱动值。 |
| i_mdio_phy_addr / i_mdio_reg_addr / o_mdio_read_data | 输入 5/5 位、输出 16 位 | 锁存目标，按字段次序收集返回数据。 |

</div>

## 功能实现

读命令依次送 ST、OP、PHYAD、REGAD，TA 转向，随后接收 16 位 MSB-first；Clause 45 地址帧和数据操作分开。

## 输入组合与预期效果

- 读 PHY ID 时在 TA 首位释放，检查下一位应答及 16 位返回；无 PHY 响应时记录缺应答，不能把全 1 返回自动认作有效 ID。

参考：[以太网接口族与厂商端口文档](../ethernet.md)。

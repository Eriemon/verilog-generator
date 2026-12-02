# AHB5 接口设计

## 模块边界

示例 `ahb5_protected_ram` 实施安全属性。在 [AHB-Lite](ahb-lite.md) 的传输时序上明确选择的安全与独占访问能力。

## 位宽与参数

示例约定 `C_ADDR_WIDTH=32` 位，数据端口 64 位；若对端使用不同地址范围，须确认映射或桥接。HNONSEC、HWRITE、HRESP 和 HREADYOUT 各 1 位。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| i_ahb_hnonsec | 可选输入，1 位 | 高标记非安全访问；与地址相位一同锁存。 |
| i_ahb_haddr / i_ahb_hwrite | 输入，`C_ADDR_WIDTH`/1 位 | 用于锁存目标与访问类型。 |
| o_ahb_hresp / o_ahb_hreadyout | 输出，各 1 位 | 在对应数据相位按规范报告结果。 |

</div>

## 功能实现

将属性和地址作为同一笔事务处理；对端未配置的扩展不得默认可用。

## 输入组合与预期效果

- 非安全访问命中受保护区域：本例返回 ERROR 并禁止写入；紧随的安全请求应独立译码。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。

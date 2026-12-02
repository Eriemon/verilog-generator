# APB4 接口设计

## 模块边界

示例 `apb4_byte_register` 支持按字节写。在 [APB3](apb3.md) 信号上确认 PSTRB 和 PPROT 实施。

## 位宽与参数

本例 `C_DATA_WIDTH=32`，设计可选 8/16/32 位；PSTRB 为 `C_DATA_WIDTH/8`（依次 1/2/4 位），PPROT 固定 3 位。地址宽另由地址映射确认，例如 16 位局部地址。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| i_apb_pstrb | 输入，(`C_DATA_WIDTH/8`) 位 | 写时第 k 位为 1 允许更新字节 k；读操作按规范驱动无效写选通。 |
| i_apb_pprot | 输入，3 位属性 | 按系统的保护属性定义检查访问权限。 |
| i_apb_psel / i_apb_penable / o_apb_pready | 入/入/出，各 1 位 | 三者高的上升沿完成。 |

</div>

## 功能实现

字节掩码须与访问完成条件相与，并定义被拒访问的响应。

## 输入组合与预期效果

- 32 位寄存器原值 0x11223344，写数据 0xAABBCCDD、PSTRB=0010，允许写时结果为 0x1122CC44。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。

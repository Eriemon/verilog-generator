# APB3 接口设计

## 模块边界

示例 `apb3_status_port` 延迟返回状态。在 [APB](apb.md) 基础上支持等待与错误响应。

## 位宽与参数

本例 `C_ADDR_WIDTH=16` 位、`C_DATA_WIDTH=32` 位，PRDATA/PWDATA 同宽；若换用其他数据宽度，须由本端和对端共同支持。PREADY、PSLVERR 各 1 位。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| o_apb_pready / o_apb_pslverr | 输出，各 1 位 | PREADY=0 延长 ACCESS；完成时 PSLVERR=1 表示错误。 |
| i_apb_paddr / o_apb_prdata | 输入 `C_ADDR_WIDTH` 位 / 输出 `C_DATA_WIDTH` 位 | 等待期间保持请求，读数据在完成沿判读。 |

</div>

## 功能实现

保持锁存的请求，区分未完成与错误完成。

## 输入组合与预期效果

- 等两拍再返回错误：前两次 ACCESS 的 PREADY=0；第三拍 ready=err=1，仅记录一次错误完成。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。

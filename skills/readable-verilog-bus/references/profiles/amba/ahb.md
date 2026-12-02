# AHB 接口设计

## 模块边界

示例 `ahb_memory_port` 为被选从端。先区分经典多管理端 AHB 和 Lite；按工程定义返回多路选择。

## 位宽与参数

本页经典 AHB 示例采用 32 位地址、32 位写/读数据、2 位 HTRANS 和 2 位 HRESP。AHB-Lite 的 HRESP 为 1 位，见其独立页。HSIZE 编码本次传输尺寸，数据总线宽度单独确认。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| i_ahb_hclk / i_ahb_hreset_n | 输入，各 1 位 | 上升沿采样，低有效复位。 |
| i_ahb_hsel / i_ahb_htrans / i_ahb_hready | 输入，1/2/1 位 | 选择且 HTRANS[1]=1、总线就绪时接受地址相位。 |
| i_ahb_haddr / i_ahb_hwrite / i_ahb_hwdata | 输入，本例 32 / 1 / 32 位 | 写方向在地址相位，写数据在该事务的数据相位。 |
| o_ahb_hrdata / o_ahb_hresp | 输出，本例 32 / 2 位 | 返回当前数据相位结果，不能按当拍的新地址选择。 |

</div>

## 功能实现

锁存地址/方向；等待期间保留当前数据相位身份。经典仲裁及完整响应编码按对端版本。

## 输入组合与预期效果

- 相邻地址 A 写、B 读：B 的地址相位可与 A 的数据相位重叠，该拍 HWDATA 仍写到 A。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。

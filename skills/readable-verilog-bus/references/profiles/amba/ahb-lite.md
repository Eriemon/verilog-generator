# AHB-Lite 接口设计

## 模块边界

示例 `ahb_lite_ram` 面向单管理端接口。地址和数据相位见 [AHB](ahb.md)，以下是从端等待与响应。

## 位宽与参数

本例 HADDR 为 32 位，HWDATA/HRDATA 以 `C_DATA_WIDTH=32` 为默认，项目也支持 64 位；最多一次传输的字节数受物理总线宽度限制。HRESP/READY 各 1 位，HTRANS 固定 2 位，HSIZE 固定 3 位。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| o_ahb_hreadyout / i_ahb_hready | 输出/输入，各 1 位 | 本从端的结束指示经互连选择，HREADY 反馈作为新地址相位推进条件。 |
| o_ahb_hresp | 输出，1 位 | 0=OKAY、1=ERROR，遵循两拍错误响应。 |
| i_ahb_htrans / i_ahb_hsize | 输入，2/3 位 | NONSEQ 或 SEQ 才代表有效地址，尺寸配合地址确定实际字节。 |

</div>

## 功能实现

等待周期锁住待完成请求，不重复写内存。

## 输入组合与预期效果

- 错误响应首拍 HRESP=1、HREADYOUT=0，随后 HRESP=1、HREADYOUT=1 完成；检查随后地址未误提交。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。

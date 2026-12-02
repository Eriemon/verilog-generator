# ONFI-NAND 接口设计

## 模块边界

示例 onfi_nand_reader 连接裸 NAND，先查参数页、页/块及 spare 布局，划清 ECC 与坏块管理职责。

## 位宽与参数

示例 x8 DQ；地址为若干个列/行地址周期，数量由器件几何决定。控制与 R/B# 各 1 位。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| io_onfi_nand_dq | 双向，8 位 | FPGA 驱动命令与地址，读数据时释放。 |
| o_onfi_nand_cle / o_onfi_nand_ale / o_onfi_nand_we_n / o_onfi_nand_re_n | 输出，各 1 位 | CLE/ALE 选择锁存对象，满足读写脉冲宽度。 |
| i_onfi_nand_rb_n | 输入，1 位 | 低忙；回到控制时钟域再判断。 |

</div>

## 功能实现

发读设置、列和行地址及相应确认命令，等待阵列到页缓存的传送，再读主区/spare。

## 输入组合与预期效果

- 对相邻两行的相同列给不同数据，确认行和列均正确；忙期间不得提交下一页结果。

参考：[ONFI NAND 接口规范](https://onfi.org/files/onfi_2_2-gold.pdf)。

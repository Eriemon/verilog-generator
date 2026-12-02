# ARINC429 接口设计

## 模块边界

示例 arinc429_word_rx 位于线路接收器后的字接口；若使用现成 HI-3593 等控制器，则 FPGA 连接其主机口。差分 A/B 不能直接当普通 LVCMOS 输入。

## 位宽与参数

每字 32 位。典型字段为 label 8、SDI 2、数据 19、SSM 2、奇校验 1 位；部分 label 的位分配有差异，须按 ICD。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_arinc429_word / i_arinc429_word_valid | 入 32 位/入 1 位 | 本例电平解码完成后在字时钟域交付。 |
| o_arinc429_label / o_arinc429_parity_error | 出 8 位/出 1 位 | 明确线序、控制器的 label 翻转选项和本地 bit 编号。 |

</div>

## 功能实现

校验、字间隔、label 筛选、SSM 与 BNR/BCD/离散量解释分别处理；先定义主机字 bit0 与规范 bit1 的映射。

## 输入组合与预期效果

- 翻转一个数据位而保留原 parity 时应报错。用非回文 label 对照接收器输出，检测 label 位序反转。

参考：[Holt HI-3593 及数据手册](https://holtic.com/hi-3593)。

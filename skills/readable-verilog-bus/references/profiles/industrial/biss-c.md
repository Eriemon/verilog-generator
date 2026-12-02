# BiSS-C 接口设计

## 模块边界

示例 biss_c_position_master 读单编码器的单向过程数据。物理收发器、传播延迟补偿与传感器 EDS/profile 单列。

## 位宽与参数

时钟和返回数据各 1 位，位置宽与状态位/CRC 长度来自传感器 profile。例选 24 位位置；CRC 的多项式、初值、反相及覆盖字段按同一 profile 确认。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| o_biss_c_ma / i_biss_c_slo | 出/入，各 1 位 | 在规定的 ACK、Start、CDS 与传感器数据时段采样。 |
| o_biss_c_position / o_biss_c_valid / o_biss_c_crc_error | 出 24 位/出 1/1 位 | 成功帧更新位置；CRC 错单独报告。 |

</div>

## 功能实现

分开等待 ACK、开始、数据和 timeout；不要将 ACK 等待长度算入位置。对 nE/nW 等低有效状态按实际传感器说明解释。

## 输入组合与预期效果

- 同一静态位置连续采两帧，若只翻转一位且 CRC 未更新，第二帧应报错并按策略保留最后可信值。

参考：[BiSS Association 单向 BiSS C 协议](https://biss-interface.com/wp-content/uploads/2024/07/BiSS_C_unidirectional_protocol_A3en.pdf)。

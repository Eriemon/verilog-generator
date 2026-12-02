# TL-UL 接口设计

## 模块边界

示例 tilelink_csr_manager 接寄存器映射，选 32 位 beat，明确部分字节写及非法访问响应。

## 位宽与参数

A.data/D.data=32，mask=4，示例地址 32 位，source ID 宽由互连配置。opcode、size 和参数字段按所选规范。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_tilelink_a_address / i_tilelink_a_mask / i_tilelink_a_data | 输入，32/4/32 位 | 与被接受的 A 请求同拍记录。 |
| o_tilelink_d_source / o_tilelink_d_data / o_tilelink_d_denied | 输出，ID 宽/32/1 位 | 本例按标准 D 字段给出响应；具体包装如 OpenTitan 须核对其错误字段。 |

</div>

## 功能实现

区分 Get 与 PutFullData/PutPartialData，以及相应 AccessAckData/AccessAck；按 mask 和访问范围产生一次副作用。

## 输入组合与预期效果

- 对 0x11223344 以 0010 掩码写 0xAABBCCDD，本例结果为 0x1122CC44；拒绝越界请求时保持原值。

参考：[SiFive TileLink 1.8.1 规范](https://www.starfivetech.com/uploads/tilelink_spec_1.8.1.pdf) · [OpenTitan TL-UL](https://opentitan.org/book/hw/ip/tlul/)。

# PLB 接口设计

## 模块边界

示例 plb_register_slave 接 PLBv46 外设端。对照实际 wrapper 的数组位序，老工程常用 [0:N-1]。

## 位宽与参数

示例地址 32 位、数据 64 位、8 个 byte enable；确认 master/slave 宽度适配及地址限定。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_plb_abus / i_plb_rnw / i_plb_be | 输入，32/1/8 位 | 地址阶段区分读写与有效字节。 |
| o_plb_addr_ack / o_plb_wr_dack / o_plb_rd_dack | 输出，各 1 位 | 示例包装分别映射 Sl_addrAck、Sl_wrDAck、Sl_rdDAck。 |

</div>

## 功能实现

区分地址确认、读写数据确认和事务完成。先把原 IP 的索引方向映射到本地 byte lane，再解释 BE。

## 输入组合与预期效果

- 地址已经 ack、写数据尚未 ack 时不重复接受地址；用四个不同字节检查窄访问未写错 lane。

参考：[AMD PLBv46 桥产品资料](https://docs.amd.com/api/khub/documents/RCYYKxQ922vvtsUU6Qrvxw/content)。

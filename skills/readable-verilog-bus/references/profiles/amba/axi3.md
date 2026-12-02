# AXI3 接口设计

## 模块边界

示例 `axi3_write_subordinate` 保留写数据 ID。端口方向参考 [AXI4 五通道](axi4.md)；AXI3 的写数据关联与突发长度编码不同。

## 位宽与参数

本例 `C_ID_WIDTH=4`，AWID/WID/BID 均为 4 位；项目可选 4/8 位，宽度两端一致。AWLEN 固定 4 位，编码 1–16 拍。示例数据宽 32 位，WSTRB 4 位。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| i_axi_wid / i_axi_awid | 输入，各 `C_ID_WIDTH` 位 | 按 WID 将已接受数据关联到对应写请求。 |
| i_axi_awlen / i_axi_wlast | 输入，4/1 位 | LEN 编码拍数减一，最后一次数据握手同时检查 WLAST。 |
| o_axi_bvalid / i_axi_bready / o_axi_bid | 出/入/出，1/1/`C_ID_WIDTH` 位 | 写应答保持至接收。 |

</div>

## 功能实现

确认实际支持的写交错深度，按对端顺序规则和缓冲能力接受事务；不能删除 WID 再按 AXI4 写队列解释。

## 输入组合与预期效果

- 若双方支持交错，先接受 ID1、ID2 两个地址，再交替发送两者数据，检查每个地址的内容及 BID；不支持交错的 profile 按约定限制输入。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。

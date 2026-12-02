# AXI4 接口设计

## 模块边界

示例 `axi4_memory_subordinate` 接受突发读写。所有通道在 ACLK 上升沿各自握手；例取 32 位数据、4 个字节选通，地址宽和 ID 宽参数化。

## 位宽与参数

示例参数 `C_ADDR_WIDTH=32`（项目支持 32/40）、`C_DATA_WIDTH=32`（本端支持 32/64/128）、`C_ID_WIDTH=4`（本端支持 4/8）。AWADDR/ARADDR 为地址宽，WDATA/RDATA 为数据宽，BID/RID 与相应请求 ID 等宽，WSTRB 为 `C_DATA_WIDTH/8`；64 位时 WSTRB 为 8 位。LEN=8 位、SIZE=3 位、BURST=2 位，例中 RESP=2 位。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| i_axi_aclk / i_axi_areset_n | 输入，各 1 位 | 低有效复位；按规范释放并清除从端发出的有效标记。 |
| i_axi_awvalid / o_axi_awready / i_axi_awaddr | 入/出各 1 位、输入 `C_ADDR_WIDTH` 位 | 同时高接受写地址，关联 AWID、AWLEN、AWSIZE、AWBURST。 |
| i_axi_wvalid / o_axi_wready / i_axi_wdata / i_axi_wstrb / i_axi_wlast | 入/出/入/入/入，1 / 1 / `C_DATA_WIDTH` / (`C_DATA_WIDTH/8`) / 1 位 | 数据握手才写选中 lane 并推进拍号，WLAST 标识最后一拍。 |
| o_axi_bvalid / i_axi_bready / o_axi_bresp / o_axi_bid | 出/入各 1 位、出 2 位/`C_ID_WIDTH` 位 | 返回写响应，停顿期间保持。 |
| i_axi_arvalid / o_axi_arready / i_axi_araddr | 入/出各 1 位、输入 `C_ADDR_WIDTH` 位 | 接受读地址及 ARID/LEN/SIZE/BURST。 |
| o_axi_rvalid / i_axi_rready / o_axi_rdata / o_axi_rlast / o_axi_rresp / o_axi_rid | 出/入/出/出/出/出，1 / 1 / `C_DATA_WIDTH` / 1 / 2 / `C_ID_WIDTH` 位 | 读数据和响应同拍，最后一拍也须握手。 |

</div>

## 功能实现

AW 和 W 独立；配对缓冲或限制 ready。检查 LEN+1、地址步进、4 KiB 边界及写数据顺序。VALID 发出后保持到握手。

## 输入组合与预期效果

- 两拍 INCR 写 AWLEN=1、每拍 4 字节：地址 0x10、0x14；第二拍 WVALID=WLAST=1、WREADY=0 时保持，不提前响应。最后数据和地址均接受后才能产生 BVALID。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。

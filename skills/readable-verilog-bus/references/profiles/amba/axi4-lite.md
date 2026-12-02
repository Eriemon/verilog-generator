# AXI4-Lite 接口设计

## 模块边界

示例 `axi_lite_register_bank` 为 32 位寄存器 subordinate。以下示例允许一笔待配对写，读通道独立。

## 位宽与参数

本例 `C_ADDR_WIDTH=16`，局部地址支持 16/32 位；`C_DATA_WIDTH=32`，支持 32/64 位。WDATA/RDATA 为 `[C_DATA_WIDTH-1:0]`，WSTRB 为 `[C_DATA_WIDTH/8-1:0]`，默认 4 位，改 64 位则 8 位。单拍，无突发长度或标准 ID 字段。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| i_axi_lite_awvalid / o_axi_lite_awready / i_axi_lite_awaddr | 入/出各 1 位、输入 `C_ADDR_WIDTH` 位 | 地址握手时锁存。 |
| i_axi_lite_wvalid / o_axi_lite_wready / i_axi_lite_wdata / i_axi_lite_wstrb | 入/出/入/入，1 / 1 / `C_DATA_WIDTH` / (`C_DATA_WIDTH/8`) 位 | 数据握手时锁存字节掩码和值。 |
| o_axi_lite_bvalid / i_axi_lite_bready / o_axi_lite_bresp | 出/入/出，1/1/2 位 | BVALID 高时应答有效，停顿时保持响应。 |
| i_axi_lite_arvalid / o_axi_lite_arready / i_axi_lite_araddr | 入/出各 1 位、输入 `C_ADDR_WIDTH` 位 | 接受一次读。 |
| o_axi_lite_rvalid / i_axi_lite_rready / o_axi_lite_rdata / o_axi_lite_rresp | 出/入/出/出，1 / 1 / `C_DATA_WIDTH` / 2 位 | 读返回握手前保持载荷。 |

</div>

## 功能实现

先有地址或先有数据都合法；两个槽均有内容时译码、按 WSTRB 更新一次并发起 B 响应。

## 输入组合与预期效果

- W 先握手，AW 晚两拍到：地址到之前寄存器保持；两者配对后更新一次。BREADY 连低三拍不得再触发写副作用。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。

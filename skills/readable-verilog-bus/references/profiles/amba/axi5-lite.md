# AXI5-Lite 接口设计

## 模块边界

示例 `axi5_lite_cfg` 为 AXI5-Lite 配置端。以单拍配置访问为起点，明确实现的 Issue、数据宽度和可选属性；不能因 AXI5 名称就开启完整突发/原子能力。

## 位宽与参数

本例 AWADDR/ARADDR 以 `C_ADDR_WIDTH=32` 表示，数据通路 `C_DATA_WIDTH=32`、选通 `C_DATA_WIDTH/8=4`。所选 Lite profile 如支持 64 位，则掩码为 8 位。扩展边带按实际版本确认。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| i_axi_lite_awvalid / o_axi_lite_awready / i_axi_lite_awaddr | 入/出/入，1/1/`C_ADDR_WIDTH` 位 | 按写地址握手采入。 |
| i_axi_lite_wvalid / o_axi_lite_wready / i_axi_lite_wstrb | 入/出/入，1/1/(`C_DATA_WIDTH/8`) | 按独立数据握手接收选通。 |
| o_axi_lite_bvalid / i_axi_lite_bready | 输出/输入，各 1 位 | 保持有效直到响应被接受。 |

</div>

## 功能实现

基本五通道详见 [AXI4-Lite](axi4-lite.md)；针对启用的扩展分别列端口和跨版本转换规则。

## 输入组合与预期效果

- 写地址先到、数据后到且只选低字节：计一次写，保持其他字节；屏蔽未配置扩展时用相同激励对照兼容端口。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。

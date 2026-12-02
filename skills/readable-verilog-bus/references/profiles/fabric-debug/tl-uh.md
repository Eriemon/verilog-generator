# TL-UH 接口设计

## 模块边界

示例 tilelink_burst_client 对接声明支持对应能力的 manager。保留 A/D 握手，不引入 TL-C 缓存探测。

## 位宽与参数

示例 beatBytes=8；32 字节数据消息包含 4 个 64 位数据拍。size 编码总尺寸，source 空间与在途数配套。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| o_tilelink_a_valid / i_tilelink_a_ready / o_tilelink_a_size | 出/入/出，1/1/配置宽 | 发送允许的请求。 |
| i_tilelink_d_valid / o_tilelink_d_ready / i_tilelink_d_data | 入/出/入，1/1/64 位 | 按操作与响应类型推进返回拍。 |

</div>

## 功能实现

Get 请求自身不携带四拍写载荷；大读的返回数据才有多拍。记录所支持的 Hint、Arithmetic/Logical 等操作，未声明能力不能默认使用。

## 输入组合与预期效果

- 读 32 字节获得四个数据拍；第三拍停顿两周期只在真实握手沿递增拍号。

参考：[SiFive TileLink 1.8.1 规范](https://www.starfivetech.com/uploads/tilelink_spec_1.8.1.pdf) · [OpenTitan TL-UL](https://opentitan.org/book/hw/ip/tlul/)。

# ATB 接口设计

## 模块边界

示例 `atb_trace_source` 输出 trace。明确 ATCLK、ATCLKEN 配置、复位释放与 trace ID。

## 位宽与参数

本例 `C_TRACE_BITS=32`，可选 32/64 位，ATBYTES 的位数为 `$clog2(C_TRACE_BITS/8)`，默认 2，64 位时为 3。字段编码为有效字节数减一，32 位时编码 3 表示 4 字节。ATID 固定 7 位。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| o_atb_atvalid / i_atb_atready / o_atb_atdata | 出/入/出，1 / 1 / `C_TRACE_BITS` 位 | 有效 ATCLK 上升沿双方为高时接受。 |
| o_atb_atid / o_atb_atbytes | 输出，7 / $clog2(`C_TRACE_BITS/8`) 位 | 随数据提供源 ID 和有效字节数编码。 |
| i_atb_afvalid / o_atb_afready | 输入/输出，各 1 位 | flush 请求从接收侧发回，发送侧完成规定处理后应答。 |

</div>

## 功能实现

待发 trace 的数据、长度和 ID 保持至接受。区分 flush 握手方向和普通 trace 方向。

## 输入组合与预期效果

- 末笔 trace 遇 ATREADY=0 同时被要求 flush：保留未送数据；下游接受且满足 flush 完成条件后才应答。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。

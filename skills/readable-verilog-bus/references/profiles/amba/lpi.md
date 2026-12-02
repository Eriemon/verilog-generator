# LPI 接口设计

## 模块边界

选型示例：为可停时钟的外设选择低功耗接口。明确电源控制器和设备两端、跨域同步、复位与可接受的功耗状态。

## 位宽与参数

本例 Q 握手各 1 位；P 握手各 1 位，PSTATE 采用示例参数 `C_PSTATE_WIDTH=4` 位（须覆盖选定状态编码）。两个 profile 没有通用的载荷数据总线。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| o_lpi_qreq_n / i_lpi_qaccept_n / i_lpi_qdeny | 控制器输出/输入/输入，各 1 位 | Q 请求与接受低有效，拒绝高有效。 |
| o_lpi_preq / o_lpi_pstate / i_lpi_paccept / i_lpi_pdeny | 出/出/入/入，1 / `C_PSTATE_WIDTH` / 1 / 1 位 | P 请求和两种应答高有效，状态编码依实现。 |

</div>

## 功能实现

单纯协商静止可选 [Q-Channel](q-channel.md)；显式选择目标功耗状态看 [P-Channel](p-channel.md)。

## 输入组合与预期效果

- 有未完成传输时请求停钟：区分设备暂未应答、接受及拒绝，只有达到确认的可停状态才执行时钟动作。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。

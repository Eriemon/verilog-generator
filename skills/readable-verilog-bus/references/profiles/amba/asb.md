# ASB 接口设计

## 模块边界

示例 `asb_bridge_slave` 面向已有 AMBA 2 ASB 系统。复用历史系统的 BCLK 时序及总线换向约定，明确地址驱动者与数据驱动者。

## 位宽与参数

本例按经典 32 位 ASB 系统使用 BA[31:0]、BD[31:0]。BTRAN 为 2 位，BWRITE、DSEL 和 BWAIT/BERROR/BLAST 各为 1 位。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| i_asb_bclk / i_asb_dsel | 输入，各 1 位 | 按 ASB 相位识别从设备选择。 |
| i_asb_ba / i_asb_bwrite / i_asb_btran | 输入，32 / 1 / 2 位 | 方向和传输类型与本次选择绑定。 |
| o_asb_bwait / o_asb_berror / o_asb_blast | 输出，各 1 位 | 按规范组合编码等待、错误、完成或突发终止响应。 |

</div>

## 功能实现

依 ASB 图逐半周期标出驱动与采样，不套用 AXI ready/valid。

## 输入组合与预期效果

- 同一选择跨等待相位时保持请求身份，最终 DONE 后才递增事务计数；换主时检查驱动交接。

参考：[Arm AMBA 官方规范入口](https://www.arm.com/architecture/system-architectures/amba/amba-specifications)。

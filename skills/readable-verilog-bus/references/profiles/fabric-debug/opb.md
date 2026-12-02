# OPB 接口设计

## 模块边界

示例 opb_gpio_slave 接 Xilinx 32 位 OPB 的选中请求，区分总线到 slave 的 OPB_* 与 slave 回到互连的 Sl_*。取得实际版本和位序。

## 位宽与参数

示例地址 32、数据 32、字节使能 4 位。老式 [0:31] 的 bit 编号和本地 [31:0] 不能只靠同名下标转换。

## 端口与采样

<div align="center">

| 示例信号 | 方向与位宽 | 功能及采样条件 |
|:---:|:---:|:---:|
| i_opb_clk / i_opb_rst / i_opb_seqaddr | 输入，各 1 位 | OPB 时钟、总线复位、顺序地址指示。按目标核手册确认复位释放及对顺序传输的支持。 |
| i_opb_select / i_opb_rnw / i_opb_abus | 入 1/1/32 位 | OPB_select 有效且地址命中本从端才处理，RNW 高表示读。 |
| i_opb_dbus / i_opb_be / o_opb_read_data | 入/入/出，32/4/32 位 | 按端点实际 lane 映射使能，例如 UG241 的 Sln_DBus。 |
| o_opb_xferack / o_opb_errack / o_opb_retry / o_opb_toutsup | 输出，各 1 位 | 分别对应传输确认、错误、重试及超时抑制，按选定从端能力连接。 |

</div>

## 功能实现

核对从端地址译码、响应周期及 sequential address 支持，避免把 PLB 分离地址/数据应答接到 OPB 的完成端口。

## 输入组合与预期效果

- 选中后延迟响应时不重复写寄存器；四个不同字节仅使能一条 BE 后读回，确认实际字节地址。

参考：[Xilinx OPB V2.0 with OPB Arbiter 数据手册](https://docs.amd.com/api/khub/documents/~JDneVzYRRlGFwkoCeBavg/content) · [UG241 从端正式端口表](https://docs.amd.com/api/khub/documents/S8Tu6FVyaj~pjrDlBWAN3w/content#page=41)。

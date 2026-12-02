# Wishbone 接口设计

## 模块边界

示例 `wb_register_target` 是 Wishbone B4 寄存器从端。明确 Classic 或 pipelined、地址单位及返回的终止类型。

## 位宽与参数

本例字节粒度 8 位，`C_ADDR_WIDTH=32`、`C_DATA_WIDTH=32`，SEL 宽为 `C_DATA_WIDTH/8=4`。可选 64 位时有 8 个 SEL；地址单位（字或字节）与具体对端一致。握手字段各 1 位。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| i_wb_clk / i_wb_rst | 输入，各 1 位 | 本例上升沿采样，复位高有效。 |
| i_wb_cyc / i_wb_stb / i_wb_we | 输入，各 1 位 | CYC、STB 高发起访问，WE 高写。 |
| i_wb_adr / i_wb_dat / i_wb_sel | 输入，`C_ADDR_WIDTH`/`C_DATA_WIDTH`/(`C_DATA_WIDTH/8`) | 按选通更新对应字节。 |
| o_wb_ack / o_wb_stall / o_wb_dat | 输出，1/1/`C_DATA_WIDTH` 位 | ACK 高终止成功事务；流水模式用 STALL 阻止接受新请求。 |

</div>

## 功能实现

Classic 等到终止；流水模式分别记录 STB 且未停顿的请求与返回的 ACK/ERR。

## 输入组合与预期效果

- 流水模式 CYC=STB=1 而 STALL=1：不入队；STALL=0 的沿接收一次，稍后 ACK 对应这笔请求。

参考：[相关接口原始规范及其他接口目录](../other.md)。

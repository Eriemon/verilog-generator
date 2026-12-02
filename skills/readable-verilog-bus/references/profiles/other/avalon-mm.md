# Avalon-MM 接口设计

## 模块边界

示例 `avalon_mm_register_agent` 提供寄存器访问。例取 waitrequestAllowance=0 与可变读延迟。

## 位宽与参数

本例 IP 配置 `C_ADDR_WIDTH=16`、`C_DATA_WIDTH=32`，每符号 8 位、byteenable 宽 `C_DATA_WIDTH/8=4`。改变宽度时同时确认寻址单位、组件声明及互连支持的宽度适配。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| i_avalon_mm_clk / i_avalon_mm_address / i_avalon_mm_read / i_avalon_mm_write | 输入，1/`C_ADDR_WIDTH`/1/1 位 | 在时钟沿识别命令；地址单位按组件配置。 |
| i_avalon_mm_writedata / i_avalon_mm_byteenable | 输入，`C_DATA_WIDTH`/(`C_DATA_WIDTH/8`) | 已接受的写按掩码更新。 |
| o_avalon_mm_waitrequest / o_avalon_mm_readdatavalid / o_avalon_mm_readdata | 输出，1/1/`C_DATA_WIDTH` 位 | 等待高推迟命令接受；读有效高时返回数据。 |

</div>

## 功能实现

区分命令接受和读数据返回，突发时按 burstcount 和实际握手推进。

## 输入组合与预期效果

- read=1 连等两拍后 waitrequest 降低，在该沿记一笔读；再过三拍 readdatavalid=1 时检查对应地址数据。

参考：[相关接口原始规范及其他接口目录](../other.md)。

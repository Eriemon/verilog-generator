# Avalon-ST 接口设计

## 模块边界

示例 `avalon_st_packet_sink` 消费分包数据。例取 readyLatency=0，四个 byte symbol/拍；其他配置需重新定义可接受拍。

## 位宽与参数

本例每符号 8 位、每拍 `C_SYMBOLS=4`，data 宽 `8*C_SYMBOLS=32`，empty 表示 0–3 个尾部空符号，宽 `$clog2(C_SYMBOLS)=2`。可选 8 个符号时为 64/3 位；单符号配置确认是否省略 empty，避免零宽端口。

## 端口与采样

<div align="center">

| 示例端口（相对本模块） | 方向与位宽 | 功能、有效值与采样条件 |
|:---:|:---:|:---:|
| i_avalon_st_valid / o_avalon_st_ready | 输入/输出，各 1 位 | 同一上升沿均高时本例接受一拍。 |
| i_avalon_st_data / i_avalon_st_startofpacket / i_avalon_st_endofpacket | 输入，(8*`C_SYMBOLS`) / 1 / 1 位 | 有效拍同时标明数据及包首尾。 |
| i_avalon_st_empty | 输入，$clog2(`C_SYMBOLS`) 位 | 在包尾表明空 symbol 数；位置由符号顺序配置决定。 |

</div>

## 功能实现

包长只累计实际接受的 symbol；SOP 与 EOP 可出现在同一有效拍。

## 输入组合与预期效果

- 单拍短包 SOP=EOP=1、empty=2、valid=ready=1：只记两个有效字节。readyLatency 改变后按新调度测同一短包。

参考：[相关接口原始规范及其他接口目录](../other.md)。

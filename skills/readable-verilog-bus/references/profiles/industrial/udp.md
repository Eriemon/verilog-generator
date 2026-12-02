# UDP 接口设计

## 模块边界

示例 udp_rx_endpoint 接收已判定为 UDP 的 IP 载荷，向应用提交独立数据报。MAC、PHY、ARP/邻居发现与 IP 分片重组须另定归属。

## 位宽与参数

UDP 头固定 8 字节，源/目的端口、长度、校验和各 16 位，网络字节序。示例应用口 C_DATA_BITS=32（本端可选 8/32/64），每字节一位 keep。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_udp_clk / i_udp_reset | 输入，各 1 位 | 用户时钟上升沿采样，本例同步高复位。 |
| o_udp_src_port / o_udp_dst_port | 输出，各 16 位 | 与已接受数据报绑定。 |
| o_udp_data / o_udp_keep / o_udp_last | 输出，C_DATA_BITS / (C_DATA_BITS/8) / 1 位 | 末拍用 keep 表示有效字节，本例先到字节在低 lane。 |
| o_udp_valid / i_udp_ready | 出/入，各 1 位 | 同高提交应用侧一拍；网络入口无法即时反压，明确缓冲满的丢包策略。 |

</div>

## 功能实现

以 Length 校验头和载荷边界；奇数字节的校验和计算末尾补零，补零不交付。校验和覆盖 IP 伪首部、UDP 头和载荷；IPv4 全零校验字段表示未计算，常规 IPv6 UDP 要求使用校验和。实际算得零时在线编码为全一。按端点策略处理非法报文，长期运行时按整报选择接受、丢弃或给出错误。

## 输入组合与预期效果

- 源端口 1000、目的端口 2000、载荷 11 22 33：Length=11，32 位末拍 keep=0111、last=1；不能向应用多交一字节。
- 空载荷的 Length=8 仍是一个数据报，约定用单独的完成事件或空拍表示；重复或丢失的数据报由应用协议决定如何处理。

参考：[IETF RFC 768](https://www.rfc-editor.org/rfc/rfc768.html) · [UDP 使用指南 RFC 8085](https://www.rfc-editor.org/rfc/rfc8085.html)。

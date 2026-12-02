# TCP 接口设计

## 模块边界

示例 tcp_stream_adapter 接在现有 TCP/IP 栈或 TOE 的应用侧。先确认连接建立/关闭、重传、窗口及拥塞控制由哪一端实现。

## 位宽与参数

TCP 端口各 16 位，序列号/确认号各 32 位；C_DATA_BITS=32（示例可取 8/32/64）。连接句柄是本地标识，例 C_CONN_BITS=4 表示最多 16 个槽。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_tcp_clk / i_tcp_connected | 输入，各 1 位 | 用户时钟域，connected 高表示当前连接已建立。 |
| i_tcp_rx_data / i_tcp_rx_keep | 输入，C_DATA_BITS / (C_DATA_BITS/8) 位 | 按约定 lane 顺序还原连续字节。 |
| i_tcp_rx_valid / o_tcp_rx_ready / i_tcp_conn_id | 入/出/入，1/1/C_CONN_BITS 位 | 握手时只推进该连接的消费指针。 |

</div>

## 功能实现

应用消息按自身长度或分隔符组帧。区分本地发送缓冲已接收、对端 TCP 已确认和远端应用已处理；协议栈负责的重复段不得重复提交到应用。

## 输入组合与预期效果

- 同一条 6 字节应用消息分别以 2+4 或一次 6 字节送到接口，应用结果应一致；两条消息合在一批返回时应能拆开。
- 接收通道停顿时保持本地数据与连接 ID；断连时按规格清理该连接未完成的应用记录。

参考：[IETF RFC 9293](https://www.rfc-editor.org/rfc/rfc9293.html)。

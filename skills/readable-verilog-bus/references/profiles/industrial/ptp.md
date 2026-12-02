# PTP 接口设计

## 模块边界

示例 ptp_timestamp_capture 是双步时钟的事件时间戳接口。确认 profile、传输方式、E2E/P2P 和时间戳参考面；伺服算法可由软件承担。

## 位宽与参数

PTP 常用 Timestamp 的 secondsField 为 48 位、nanosecondsField 为 32 位；sequenceId 为 16 位。纳秒 < 10^9。本地时钟分辨率与时间戳精度独立说明。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_ptp_event / i_ptp_seq_id | 输入，1/16 位 | 在选定 MAC/PHY 参考点捕获，和域、源端口、消息类型关联。 |
| o_ptp_seconds / o_ptp_nanoseconds | 输出，48/32 位 | 同一原子快照。 |
| o_ptp_stamp_valid / i_ptp_stamp_ready | 出/入，各 1 位 | 用户域按握手读取缓存的时间戳。 |

</div>

## 功能实现

硬件先在事件点取时，再跨域送元数据，不能把软件读寄存器时刻当接收时刻。双步 Sync 的精确发时来自相应 Follow_Up。

## 输入组合与预期效果

- 连续两个 Sync 的 Follow_Up 交错到达：按源、域和序列号匹配。
- 秒边界前捕获的事件在秒边界后读出，秒和纳秒仍属于同一时刻。

参考：[Microchip IEEE 1588 时间戳端点](https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ProductDocuments/DataSheets/IEEE1588v2-Precision-Time-Protocol-Enabled-10-100-Mbps-Ethernet-End-Point-Connection-with-8-or-16-Bit-Host-Bus-Interface-DS00002640A.pdf)。

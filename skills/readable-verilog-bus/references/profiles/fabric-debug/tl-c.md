# TL-C 接口设计

## 模块边界

示例 tilelink_cache_client 连接一致性 manager。明确缓存块大小、权限模型、source/sink 编号与每通道缓冲。

## 位宽与参数

示例缓存块 64 B、beat 8 B，整块数据共 8 拍；B/C/E 的消息类型和标识按规范实例配置。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_tilelink_b_valid / o_tilelink_b_ready | 入/出，各 1 位 | 接收探测请求。 |
| o_tilelink_c_valid / i_tilelink_c_ready / o_tilelink_c_data | 出/入/出，1/1/64 位 | 提交探测应答或主动释放，按消息类型决定是否带数据。 |
| o_tilelink_e_valid / i_tilelink_e_ready / o_tilelink_e_sink | 出/入/出，1/1/sink ID 宽 | 对需要的 grant 给出完成确认。 |

</div>

## 功能实现

关联 Probe/ProbeAck、Release/ReleaseAck 以及 Grant/GrantAck，确保脏数据和权限状态一致；不同消息不可共用一个“任意有效即完成”。

## 输入组合与预期效果

- 脏缓存行被 probe 且 C 侧停顿，保留数据和身份直到完整交付；E 确认应使用对应 grant 的 sink。

参考：[SiFive TileLink 1.8.1 规范](https://www.starfivetech.com/uploads/tilelink_spec_1.8.1.pdf) · [OpenTitan TL-UL](https://opentitan.org/book/hw/ip/tlul/)。

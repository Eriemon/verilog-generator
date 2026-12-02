# SRIO 接口设计

## 模块边界

示例 srio_request_adapter 使用 Serial RapidIO Gen2 核，确认 endpoint、Destination ID、端口宽度与支持的传输类型。

## 位宽与参数

小/大系统可用 8/16 位 Device ID；本地数据口示例 64 位、8 位字节选通，lane 数与其独立。事务标记按所选核定义。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| o_srio_req_valid / i_srio_req_ready / o_srio_req_data | 出/入/出，1/1/64 位 | 本地发送请求握手，待接收时保持载荷。 |
| i_srio_rsp_valid / i_srio_rsp_tid / i_srio_link_up | 输入，1/核定义/1 位 | 按类型与 TID 匹配需要应答的请求。 |
| o_srio_tx_p / o_srio_tx_n / i_srio_rx_p / i_srio_rx_n | 出/出/入/入，各 C_LANES 位 | 示例 x1 或 x4，每 lane 每方向一对差分，参考时钟来自板上 GT 时钟源。 |

</div>

## 功能实现

明确 NREAD、NWRITE、NWRITE_R、DOORBELL 或 maintenance 的角色。用户口接受、物理链路可靠交付与端到端回应分别记账。

## 输入组合与预期效果

- NWRITE_R 提交后等待匹配响应；不能把普通无响应 NWRITE 的完成条件复制到读请求。

参考：[AMD Serial RapidIO Gen2 产品指南](https://docs.amd.com/api/khub/documents/Luk12rdrFYCgbBaAuUszUg/content)。

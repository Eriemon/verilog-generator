# PCIe 接口设计

## 模块边界

示例 `pcie_bar_completer` 为 Endpoint 的 BAR 寄存器访问逻辑，连接 AMD 硬核的 CQ 请求和 CC 完成通道。DMA 主动发请求另外使用 RQ/RC。须先确认角色、硬核版本、代际、lane 与是否 straddle。

## 位宽与参数

示例非 straddle 用户口选 `C_PCIE_DATA_BITS=128`（与生成的 IP 配置一致），CQ/CC TKEEP 每 DWORD 一位，宽 `C_PCIE_DATA_BITS/32=4`；字节使能另由请求描述符/边带解释。TUSER 宽由具体 IP 和模式导出。x4 物理链路每方向四对线。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_pcie_user_clk / i_pcie_user_reset / i_pcie_link_up | 输入，各 1 位 | 本例硬核用户时钟、同步高复位及链路状态；板侧 PERST# 极性另列。 |
| i_pcie_cq_tvalid / o_pcie_cq_tready / i_pcie_cq_tdata | 入/出/入，1/1/C_PCIE_DATA_BITS 位 | 上升沿双方高才接受请求描述符或数据。 |
| i_pcie_cq_tkeep / i_pcie_cq_tlast | 输入，C_PCIE_DATA_BITS/32 与 1 位 | 标记有效 DWORD 和非 straddle 包尾。 |
| o_pcie_cc_tvalid / i_pcie_cc_tready / o_pcie_cc_tdata | 出/入/出，1/1/C_PCIE_DATA_BITS 位 | 读请求的完成描述符及数据按硬核布局打包，停顿保持。 |

</div>

## 功能实现

按 BAR 命中、操作类型、地址与字节使能解码。Memory Write 为 posted；Memory Read 的 Completion with Data 关联 Requester ID、Tag、长度、Byte Count 和 Lower Address。链路训练成功、枚举分配 BAR、用户请求完成是不同阶段。

## 输入组合与预期效果

- 主机对 BAR0 发一 DWORD 写，偏移 0x10 且只使能一个字节：仅对应字节更新一次，不为该 posted 写发 CC。
- 随后读同一位置，CC 被反压两拍：保持同一完成包及 Tag，握手后才释放。复位或链路断开时按硬核约定处理在途请求。

参考：[AMD PG213 CQ 接口](https://docs.amd.com/r/en-US/pg213-pcie4-ultrascale-plus/Completer-Request-Interface) · [straddle 配置](https://docs.amd.com/r/en-US/pg213-pcie4-ultrascale-plus/Straddle-Option-on-CQ-CC-and-RQ-Interfaces)。

# Logos2 HSSTLP：区分 PLL 就绪、接收就绪和字同步

**适用目标**　pangomicro / Logos2 / transceiver。从 PG2L25H/50H/100H 等型号的 SERDES lane 表开始，随后导出与选定位置匹配的包装。

以 PDS 2022.2-SP6.10 的 ipm2l_hsstlp_wrapper_v1_9 单 lane 0 为例。这是生成 PHY 内层的接口。用户通常连接 IP 顶层和随核复位状态机；不同编码/位宽模式的内部总线还承载控制字段。

## 用途

在 Logos2 HSSTLP 接收通路上判定链路是否已经可以交付数据。业务侧同时检查 PLL 就绪、接收 lane 就绪，并在所选 PCS 模式要求时等待字同步。

## 端口与参数

| formal | 方向/位数 | 工程连接 |
|---|---|---|
| REFCLK_CML_P_0、REFCLK_CML_N_0 | 入，各 1 | 专用差分参考脚；按生成配置选择参考源 |
| P_PLL_READY_0 | 出 1 | PLL 已就绪，不能代替接收数据就绪 |
| P_RX_SIGDET_STATUS_0、P_RX_READY_0 | 出，各 1 | 区分线路检测和接收通道状态 |
| P_PCS_LSM_SYNCED_0 | 出 1 | 使用该 PCS 同步功能时作为协议层训练条件之一 |
| P_RCLK2FABRIC_0、P_TCLK2FABRIC_0 | 出，各 1 | 接收/发送派生时钟，按生成例接回用户时钟网络 |
| P_TDATA_0、P_RDATA_0 | 入 46、出 47 | 此版内层接口，payload 位和 K 字符位置按模式映射 |
| P_RX_SDP_0、P_RX_SDN_0；P_TX_SDP_0、P_TX_SDN_0 | 差分 RX 入、TX 出 | 连接选定 lane 的物理收发引脚 |

## 接线与时序

用生成目录的 PLL、TX lane 和 RX lane 复位状态机处理 PMA/PCS 顺序。管理逻辑先看到参考时钟稳定与 PLL 就绪，再看 RX 状态与字同步。跨管理域观察各状态前须同步；训练完成后才计入业务数据。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: HSSTLP
// Module Name: hsstlp_example
// Description: Demonstrates transceiver clock or status handling.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: HSSTLP.md
// Dependencies: None
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: HSSTLP
// 模块名称: hsstlp_example
// 模块说明: 在 Logos2 HSSTLP 接收通路上判定链路是否已经可以交付数据。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: HSSTLP.md
// 依赖文件: 无
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module hsstlp_example
(
	//----------------收发器接口----------------//
	input wire i_pll_ready_mgmt,                // 管理域观察到的 PLL 状态
	input wire i_rx_ready_mgmt,                 // 管理域观察到的接收就绪状态
	input wire i_use_pcs_sync,                  // 选择按 PCS 同步状态判定
	input wire i_pcs_synced_mgmt,               // 管理域观察到的 PCS 同步状态
	output wire o_rx_usable                     // 接收链路可交付载荷
);

	//---------------输出信号连线---------------//
	// 管理层示意；*_mgmt 来自管理域同步器，i_use_pcs_sync 是本配置的静态选择。
	assign o_rx_usable = i_pll_ready_mgmt && i_rx_ready_mgmt &&
					 (!i_use_pcs_sync || i_pcs_synced_mgmt);
endmodule
```

## 输入与预期

![本例时序](hsstlp-timing.svg)

[WaveDrom 源文件](hsstlp-timing.json)

本例要求 PCS 同步；失去同步即撤销可用标志。

记录启动时 PLL_READY、RX_READY、LSM_SYNCED 各自的首次有效时刻。仅 PLL 就绪时业务计数应为零。内部回环发送训练/递增序列后检查字边界、序号和误码，再断开接收并恢复重训。不要以本地回环结果代替连接器/PCB 眼图。

[Logos2 资料与 SERDES 能力](https://www.pangomicro.com/en/product/logos_family/195.html)；formal 核对 PDS 的 ip/module_ip/ipm2l_flex_hsstlp 下 rtl 与 rst 示例。

### 本系列依据

- [Logos2 GTP 分类与 FIFO18K_E1](https://www.pangomicro.com/en/uploads/67142089_1729131824.pdf)
- [Logos2 数据手册](https://www.pangomicro.com/en/uploads/13964872_1729131653.pdf)
- [PG2L/PG2T DDR 引脚表](https://www.pangomicro.com/en/uploads/17503246_1729499157.pdf)

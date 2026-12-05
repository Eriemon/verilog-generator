# XPHY · 通过 Advanced I/O Wizard 接入源同步收发

**适用目标**　xilinx / Versal AI Core。Versal AI Core 高性能源同步串并转换走 XPIO 的 XPHY。直接移植 ISERDESE2/E3 或 OSERDESE2/E3 不能完成该架构的迁移。

## 用途

在 Versal XPIO 上构建源同步串并接口。本页给出 Advanced I/O Wizard 生成接口的接收条件，使业务逻辑在接口就绪、字已对齐且数据有效时接收并行字。

## 参数与连接

选择 XPIO bank、lane、数据方向、串化比和转发时钟，再生成 wrapper 及管脚约束。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: XPHY
// Module Name: xphy_example
// Description: Demonstrates serial/parallel conversion.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: XPHY.md
// Dependencies: None
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: XPHY
// 模块名称: xphy_example
// 模块说明: 在 Versal XPIO 上构建源同步串并接口。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: XPHY.md
// 依赖文件: 无
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module xphy_example
(
	//-----------------串并转换-----------------//
	input wire i_intf_ready_user,               // 用户接口就绪指示
	input wire i_word_aligned,                  // 接收字边界已对齐
	input wire i_rx_word_valid,                 // 接收并行字有效
	output wire o_rx_accept                     // 接收接口接受本拍数据
);

	//---------------输出信号连线---------------//
	// wrapper 侧监测：intf_rdy 已同步到业务域，训练器另给出字对齐状态。
	assign o_rx_accept = i_intf_ready_user && i_word_aligned && i_rx_word_valid;
endmodule
```

## 采样与边界

intf_rdy 属于 ctrl_clk 域，表示接口复位序列完成。业务域还要等待校准和训练约定成立，再接收 IP 的并行数据；具体数据端口名依 Wizard 的接口命名而定。

## 输入与预期

![本例时序](xphy-timing.svg)

[WaveDrom 源文件](xphy-timing.json)

三个用户域条件同时成立才接收数据字。

未就绪时阻止业务计数；待接口就绪后传 00、FF 和每 lane 不同的 walking-one。核对 nibble 到 pin 的映射、边沿及 lane 对齐，再测试重启后的首次有效字。

[PG320 · 接口就绪与 fabric 信号](https://docs.amd.com/r/en-US/pg320-advanced-io-wizard/Ports-Connected-to-Adaptive-SoC-General-Interconnect-Logic) · [UG1273 · 高性能 I/O 迁移](https://docs.amd.com/r/en-US/ug1273-versal-acap-design/High-Performance-I/O)

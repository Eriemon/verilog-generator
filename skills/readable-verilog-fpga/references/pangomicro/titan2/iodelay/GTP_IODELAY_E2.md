# GTP_IODELAY_E2

**适用目标**　Pango Titan2 / iodelay。

DDR 源同步接收中的一个物理数据延迟单元。此例将 tap 固定为 0x10，观察输入边沿经延迟路径传至输出。完整 DDR 通道的 DQS、训练与字节组连接由匹配封装的 HMIC 配置产生。

## 用途

在物理 I/O 数据路径中按 tap 调整边沿的到达时间。适合源同步或 DDR 接收中需要补偿数据与采样时钟偏差的单条信号。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_IODELAY_E2
// Module Name: gtp_iodelay_e2_example
// Description: Uses GTP_IODELAY_E2 for pin delay control.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_IODELAY_E2.md
// Dependencies: GTP_IODELAY_E2
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_IODELAY_E2
// 模块名称: gtp_iodelay_e2_example
// 模块说明: 在物理 I/O 数据路径中按 tap 调整边沿的到达时间。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_IODELAY_E2.md
// 依赖文件: GTP_IODELAY_E2
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_iodelay_e2_example
(
	//-----------------延时控制-----------------//
	output wire o_data,                         // DO：经过所选延迟路径的数据
	input wire i_data                           // DI：来自物理 I/O 路径的数据
);

	//--------------模块实例化区域--------------//
	// GTP_IODELAY_E2：在物理 I/O 数据路径中按 tap 调整边沿的到达时间。
	GTP_IODELAY_E2 #(
		.DELAY_STEP_SEL("PARAMETER"),           // 参数，从静态参数取 tap 码。
		.DELAY_STEP_VALUE(8'h10),               // 参数，固定 tap 选择码，合法上限 F7。
		.TDELAY_EN("FALSE")                     // 参数，关闭动态控制锁存。
	)u_core(
		.DO(o_data),                            // 1 位，经过所选延迟路径的数据。
		.DI(i_data),                            // 1 位，来自物理 I/O 路径的数据。
		.DELAY_SEL(1'b0),                       // 1 位，选择第 0 条延迟路径。
		.DELAY_STEP(8'b0),                      // 8 位，参数方式下端口 tap 码未选用。
		.EN_N(1'b0)                             // 1 位，低有效控制，保持使能。
	);
endmodule
```

## 输入与预期

输入翻转并保持足够长时间后，DO 应同极性跟随 DI。波形定性表示边沿次序，实际延迟量依速度等级、校准和布局而定。

![本例时序](gtp_iodelay_e2-timing.svg) · [时序图源文件](gtp_iodelay_e2-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_IODELAY_E2.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

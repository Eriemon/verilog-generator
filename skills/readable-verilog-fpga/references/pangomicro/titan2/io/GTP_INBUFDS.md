# GTP_INBUFDS

**适用目标**　Pango Titan2 / io。

本例使用差分对。在引脚约束中绑定封装焊盘并设置与对端及 bank 电压相符的 I/O 标准。

## 用途

把板外一对互补差分信号接收为一个内部逻辑位。适合普通差分数据或源同步接口的输入端，需按板级电气标准选择管脚对和终端。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_INBUFDS
// Module Name: gtp_inbufds_example
// Description: Uses GTP_INBUFDS for pin buffering.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_INBUFDS.md
// Dependencies: GTP_INBUFDS
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_INBUFDS
// 模块名称: gtp_inbufds_example
// 模块说明: 把板外一对互补差分信号接收为一个内部逻辑位。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_INBUFDS.md
// 依赖文件: GTP_INBUFDS
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_inbufds_example
(
	//---------------管脚缓冲接口---------------//
	output wire o_rx,                           // O：逻辑侧接收焊盘电平
	input wire i_pad_p,                         // I：板侧接收输入
	input wire i_pad_n                          // IB：差分接收负端
);

	//--------------模块实例化区域--------------//
	// GTP_INBUFDS：把板外一对互补差分信号接收为一个内部逻辑位。
	GTP_INBUFDS #(
		.IOSTANDARD("DEFAULT")                  // 参数，电气标准由本工程的管脚约束确定。
	)u_core(
		.O(o_rx),                               // 1 位，逻辑侧接收焊盘电平。
		.I(i_pad_p),                            // 1 位，板侧接收输入。
		.IB(i_pad_n)                            // 1 位，差分接收负端。
	);
endmodule
```

## 输入与预期

驱动稳定的 0、1、0、1，逻辑侧跟随输入。差分测试保持两端互补。

![本例时序](gtp_inbufds-timing.svg) · [时序图源文件](gtp_inbufds-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_INBUFDS.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

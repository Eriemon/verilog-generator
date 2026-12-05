# GTP_INBUFGDS

**适用目标**　Pango Titan2 / io。

本例使用差分对。在引脚约束中绑定封装焊盘并设置与对端及 bank 电压相符的 I/O 标准。

## 用途

接收板上差分时钟源的正负端，为器件内部时钟通路提供单个时钟信号。适合参考源使用差分时钟对、且所选封装提供匹配时钟输入管脚的设计。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_INBUFGDS
// Module Name: gtp_inbufgds_example
// Description: Uses GTP_INBUFGDS for pin buffering.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_INBUFGDS.md
// Dependencies: GTP_INBUFGDS
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_INBUFGDS
// 模块名称: gtp_inbufgds_example
// 模块说明: 接收板上差分时钟源的正负端，为器件内部时钟通路提供单个时钟信号。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_INBUFGDS.md
// 依赖文件: GTP_INBUFGDS
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_inbufgds_example
(
	//---------------管脚缓冲接口---------------//
	output wire o_rx,                           // O：逻辑侧接收焊盘电平
	input wire i_pad_p,                         // I：板侧接收输入
	input wire i_pad_n                          // IB：差分接收负端
);

	//--------------模块实例化区域--------------//
	// GTP_INBUFGDS：接收板上差分时钟源的正负端，为器件内部时钟通路提供单个时钟信号。
	GTP_INBUFGDS #(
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

![本例时序](gtp_inbufgds-timing.svg) · [时序图源文件](gtp_inbufgds-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_INBUFGDS.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)

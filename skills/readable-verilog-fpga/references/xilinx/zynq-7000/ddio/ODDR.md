# ODDR 与 ODDRE1：转发时钟和双沿数据

**适用目标**　xilinx / Zynq-7000 / ddio。原语 `IBUFDS`/`OBUFDS`、`ODDR`/`IDDR`。按 bank、差分对及采样边沿选型。

7 Series 的 ODDR 在一个 I/O 输出寄存器内复用两路数据。下面取 OPPOSITE_EDGE、同步置复位。给外部器件转发同相时钟时将 D1 接 1、D2 接 0；当作数据发送器时分别连接上升沿位和下降沿位。

## 用途

把一个周期内的两个并行数据位分别送到输出时钟的两个边沿。适合源同步 DDR 发送端，需要在一根数据线上每周期传两位。

## 端口与参数

| formal | 方向/位数 | 本例行为 |
|---|---|---|
| C | 入 1 | 源时钟，两个边沿均参与传输 |
| D1 | 入 1 | 上升沿采入 |
| D2 | 入 1 | 下降沿采入；SAME_EDGE 模式则在上升沿与 D1 一起采入 |
| CE | 入 1 | 置 1 允许更新 |
| R、S | 入，各 1 | 本例 S 固定为 0，R 为高时复位；不要同时置位和复位 |
| Q | 出 1 | 接单端输出缓冲；差分时只接一只 OBUFDS 的数据输入 |

## 接线与时序

上升沿前建立 D1，下降沿前建立 D2。若字节数据均从同一上升沿域发出，可选 SAME_EDGE 后重新对齐首对数据。转发时钟应在输出端建 generated clock，并对伴随数据指定外部 setup/hold 预算。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: ODDR
// Module Name: oddr_example
// Description: Uses ODDR for double-data-rate I/O.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: ODDR.md
// Dependencies: ODDR
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: ODDR
// 模块名称: oddr_example
// 模块说明: 把一个周期内的两个并行数据位分别送到输出时钟的两个边沿。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: ODDR.md
// 依赖文件: ODDR
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module oddr_example
(
	//----------------时钟与复位----------------//
	input wire i_clk,                           // C：双沿发送时钟；每周期输出两个位

	//---------------双沿数据接口---------------//
	input wire i_rise,                          // D1：上升沿发送的数据位
	input wire i_fall,                          // D2：下降沿采入并发送的数据位

	//----------------时钟与复位----------------//
	input wire i_reset,                         // R：高有效复位，按 SYNC 设置处理

	//---------------双沿数据接口---------------//
	output wire o_pad_data                      // Q：串行单比特输出，接对应引脚的输出缓冲
);

	//--------------模块实例化区域--------------//
	// 两路数据分别由正沿和负沿发送。
	ODDR #(
		.DDR_CLK_EDGE("OPPOSITE_EDGE"),         // 参数，D1、D2 各在自己的有效边沿采入。
		.INIT(1'b0),                            // 参数，上电初始输出为 0。
		.SRTYPE("SYNC")                         // 参数，S/R 随有效时钟边沿生效。
	)u_ddr(
		.Q(o_pad_data),                         // 1 位，串行单比特输出，接对应引脚的输出缓冲。
		.C(i_clk),                              // 1 位，双沿发送时钟；每周期输出两个位。
		.CE(1'b1),                              // 1 位，使能恒高，每个有效边沿都更新。
		.D1(i_rise),                            // 1 位，上升沿发送的数据位。
		.D2(i_fall),                            // 1 位，下降沿采入并发送的数据位。
		.R(i_reset),                            // 1 位，高有效复位，按 SYNC 设置处理。
		.S(1'b0)                                // 1 位，固定为 0，本例不使用置位。
	);
endmodule
```

## 输入与预期

![本例时序](oddr-timing.svg)

[WaveDrom 源文件](oddr-timing.json)

已退出复位并进入稳定输出，两个并行输入保持相反。观察连续四个输出边沿后的稳定值。

仿真等待 glbl.GSR 释放，再依次驱动两对 (1,0)、(0,1)。在四个边沿后检查 Q 依次为 1、0、0、1。UltraScale/UltraScale+ 的 ODDRE1 使用 C、D1、D2、SR、Q，无 CE；正常使用时两位取自同一上升沿，下降沿发第二位。迁移带 CE 的设计时需在并行输入端实现保持并重新验证。

[UG953 · ODDR](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/ODDR) · [UG974 · ODDRE1](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries/ODDRE1)

### 本系列依据

- [UG953 器件库](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries)
- [MIG 用户接口](https://docs.amd.com/r/en-US/mig/User-Interface)

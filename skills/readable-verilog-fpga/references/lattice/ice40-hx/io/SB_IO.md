# SB_IO：单端双向口的 PIN_TYPE 与使能

**适用目标**　lattice / iCE40 HX / io。`SB_IO` 通过 PIN_TYPE 选择输入/输出寄存、三态及双沿路径，核对封装和上拉能力。

iCE40 的 SB_IO 在一个单元内配置输入、输出及其寄存方式。本例是无寄存的双向数据线，OUTPUT_ENABLE 为高时驱动，低时释放。与高电平三态控制的 Gowin OEN 极性相反。

## 用途

用 iCE40 I/O 单元控制焊盘驱动与回读。适合本例这类开漏接口，发送低电平时打开驱动，发送高电平时释放线路并由板级上拉恢复。

## 端口与参数

| formal/参数 | 类型 | 本例设置 |
|---|---|---|
| PACKAGE_PIN | inout 1 | 顶层封装管脚 |
| PIN_TYPE | 6 位常量 | 101001 为组合输出使能、简单输出与简单输入 |
| OUTPUT_ENABLE、D_OUT_0 | 入，各 1 | en=1 将 D_OUT_0 送 pad |
| D_IN_0 | 出 1 | 回读管脚实际值 |
| PULLUP | 参数 1 位 | 根据外部上拉及支持的管脚决定 |

## 接线与时序

在开漏应用中 D_OUT_0 固定为零；拉低请求直接作为 OUTPUT_ENABLE。若使用输入/输出寄存或双沿模式，时钟和 CLOCK_ENABLE 要与新的 PIN_TYPE 对应。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: SB_IO
// Module Name: sb_io_example
// Description: Uses SB_IO for pin buffering.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: SB_IO.md
// Dependencies: SB_IO
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: SB_IO
// 模块名称: sb_io_example
// 模块说明: 用 iCE40 I/O 单元控制焊盘驱动与回读。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: SB_IO.md
// 依赖文件: SB_IO
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module sb_io_example
(
	//---------------管脚缓冲接口---------------//
	input wire i_drive_low,                     // OUTPUT_ENABLE：高时驱动低电平，低时释放
	inout wire io_pad,                          // PACKAGE_PIN：顶层双向物理管脚
	output wire o_sample_in                     // D_IN_0：回读管脚实际电平，送给采样逻辑
);

	//--------------模块实例化区域--------------//
	// iCE40 开漏管脚，板外上拉。
	SB_IO #(
		.PIN_TYPE(6'b101001),                   // 参数，组合使能、简单输入和输出模式。
		.PULLUP(1'b0)                           // 参数，关闭内部上拉，本例使用板外上拉。
	)u_pin(
		.PACKAGE_PIN(io_pad),                   // 1 位，顶层双向物理管脚。
		.OUTPUT_ENABLE(i_drive_low),            // 1 位，高时驱动低电平，低时释放。
		.D_OUT_0(1'b0),                         // 1 位，固定为 0，实现开漏驱动。
		.D_IN_0(o_sample_in)                    // 1 位，回读管脚实际电平，送给采样逻辑。
	);
endmodule
```

## 输入与预期

![本例时序](sb_io-timing.svg)

[WaveDrom 源文件](sb_io-timing.json)

板级上拉有效。撤销开漏驱动后，等待引脚达到高电平再读取。

仿真用 pullup(pad)。drive_low=0 且外设释放应读 1；drive_low=1 读 0。将本端释放同时由对端拉低，D_IN_0 仍必须读 0。这一拍可检测错把输出寄存器当作 pin 回读的错误。

[iCE40 Technology Library](https://www.latticesemi.com/-/media/LatticeSemi/Documents/TechnicalBriefs/FPGA-TN-02026-3-2-iCE40-Technology-Library.ashx?document_id=52206) · [GitHub · SB_IO 模型](https://github.com/YosysHQ/yosys/blob/main/techlibs/ice40/cells_sim.v)

### 本系列依据

- [iCE40 技术库](https://www.latticesemi.com/-/media/LatticeSemi/Documents/TechnicalBriefs/FPGA-TN-02026-3-2-iCE40-Technology-Library.ashx?document_id=52206)
- [GitHub · Yosys iCE40 原语声明](https://github.com/YosysHQ/yosys/blob/main/techlibs/ice40/cells_sim.v)

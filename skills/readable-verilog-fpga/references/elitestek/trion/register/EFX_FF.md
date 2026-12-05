# Trion EFX_FF：给同步级选择极性与优先级

**适用目标**　elitestek / Trion / register。单比特同步链用目的时钟；异步数据经双时钟 FIFO。板级 DDIO 采样仍按源同步约束。

EFX_FF 是单个寄存器原语。例为上升沿、使能高、同步清零高、清零优先。用两个普通同步级处理异步电平时，两级应一直使能，中间不插组合逻辑。

## 用途

将一位状态映射到带使能和置位/复位控制的 Trion 触发器。适合必须明确复位与时钟使能优先级的寄存边界；搭建电平同步链时还要加入后续同步级。

## 端口与参数

| formal/参数 | 类型 | 本例 |
|---|---|---|
| D、Q | 入/出，各 1 位 | 上升沿采样 D，Q 保持到下一次有效采样 |
| CLK、CE、SR | 入，各 1 位 | 时钟、使能、置位/复位 |
| SR_SYNC、SR_VALUE | 均为 1 位参数 | 设为 1、0 表示同步清零 |
| SR_SYNC_PRIORITY | 1 位参数 | 1 使同步 SR 优先于 CE |
| CLK_POLARITY、CE_POLARITY、SR_POLARITY | 1 位参数 | 均为 1 表示上升沿/高有效 |

## 接线与时序

对照库声明确认所选系列，例子使用 Trion 参数。若清零本身来自异步域，先处理其断言/释放约定，再把稳定控制送入此单元。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。其中`d` 对应 `i_data`、`en` 对应 `i_enable`、`q` 对应 `o_data`。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: EFX_FF
// Module Name: efx_ff_example
// Description: Uses EFX_FF for register updates.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: EFX_FF.md
// Dependencies: EFX_FF
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: EFX_FF
// 模块名称: efx_ff_example
// 模块说明: 将一位状态映射到带使能和置位/复位控制的 Trion 触发器。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: EFX_FF.md
// 依赖文件: EFX_FF
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module efx_ff_example
(
	//----------------寄存器数据----------------//
	input wire i_data,                          // D：待采样的数据位

	//----------------时钟与复位----------------//
	input wire i_clk,                           // CLK：本配置为上升沿时钟

	//----------------寄存器数据----------------//
	input wire i_enable,                        // CE：高使能；无复位且低时保持旧值

	//----------------时钟与复位----------------//
	input wire i_reset,                         // SR：高有效同步清零，在有效沿优先处理

	//----------------寄存器数据----------------//
	output wire o_data                          // Q：寄存输出，在有效更新后保持
);

	//--------------模块实例化区域--------------//
	// 同步清零在使能无效时也能清除 Q。
	EFX_FF #(
		.SR_SYNC(1'b1),                         // 参数，1 选择时钟沿同步复位。
		.SR_VALUE(1'b0),                        // 参数，复位后 Q 取 0。
		.SR_SYNC_PRIORITY(1'b1)                 // 参数，1 令同步复位优先于使能。
	)u_sample(
		.D(i_data),                             // 1 位，待采样的数据位。
		.Q(o_data),                             // 1 位，寄存输出，在有效更新后保持。
		.CLK(i_clk),                            // 1 位，本配置为上升沿时钟。
		.CE(i_enable),                          // 1 位，高使能；无复位且低时保持旧值。
		.SR(i_reset)                            // 1 位，高有效同步清零，在有效沿优先处理。
	);
endmodule
```

## 输入与预期

![本例时序](efx_ff-timing.svg)

[WaveDrom 源文件](efx_ff-timing.json)

输入在采样沿前稳定。输出按沿后值显示，使能低时保持上次结果。

先给 en=1、d=1 的上升沿得到 q=1，再给 en=0、d=0 保持 1。保持 en=0 并令 reset=1，下一沿 q=0；该竞争用例可以检出 SR/CE 优先级配反。

[Trion 原语指南](https://www.efinixinc.com/docs/efinity-quantum-primitives-ug-v4.4.pdf) · [GitHub · EFX_FF 模型](https://github.com/YosysHQ/yosys/blob/main/techlibs/efinix/cells_sim.v)

### 本系列依据

- [易灵思系列及 Efinity 工具入口](https://www.elitestek.com/index.html)
- [Trion I/O 与 DDIO](https://www.efinixinc.com/docs/trion-interfaces-ug-v8.5.pdf)
- [Trion 原语表](https://www.efinixinc.com/docs/efinity-quantum-primitives-ug-v4.4.pdf)
- [Efinity FIFO IP 与版本说明](https://www.efinixinc.com/support/ip/fifo.php)

# SB_SPRAM256KA

**适用目标**　lattice/ice40-ultraplus / spram。

UltraPlus 的 256 Kbit 单端口块，容量为 16K × 16。两端口 EBR 应另查 SB_RAM40_4K。

## 用途

用 iCE40 UltraPlus 的大容量单端口 RAM 保存采样记录或帧数据。读写共用访问端口，适合能按周期轮流读写、又需要按四位一组更新数据的缓存。

## 完整示例

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: SB_SPRAM256KA
// Module Name: sb_spram256ka_example
// Description: Uses SB_SPRAM256KA for single-port RAM access.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: SB_SPRAM256KA.md
// Dependencies: SB_SPRAM256KA
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: SB_SPRAM256KA
// 模块名称: sb_spram256ka_example
// 模块说明: 用 iCE40 UltraPlus 的大容量单端口 RAM 保存采样记录或帧数据。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: SB_SPRAM256KA.md
// 依赖文件: SB_SPRAM256KA
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module sb_spram256ka_example
(
	//----------------时钟与复位----------------//
	input wire i_clk,                           // CLOCK：同步访问上升沿

	//----------------存储器访问----------------//
	input wire i_select,                        // CHIPSELECT：选中本块
	input wire i_write,                         // WREN：高写低读
	input wire [13:0] i_addr,                   // ADDRESS：16384 个字的字地址
	input wire [15:0] i_word,                   // DATAIN：待写入的四个半字节
	input wire [3:0] i_mask,                    // MASKWREN：每个高位使能对应的四位数据
	output wire [15:0] o_word                   // DATAOUT：读沿后的输出，写沿结果忽略
);

	//--------------模块实例化区域--------------//
	// SB_SPRAM256KA：用 iCE40 UltraPlus 的大容量单端口 RAM 保存采样记录或帧数据。
	SB_SPRAM256KA u_core(
		.ADDRESS(i_addr),                       // 14 位，16384 个字的字地址。
		.DATAIN(i_word),                        // 16 位，待写入的四个半字节。
		.MASKWREN(i_mask),                      // 4 位，每个高位使能对应的四位数据。
		.WREN(i_write),                         // 1 位，高写低读。
		.CHIPSELECT(i_select),                  // 1 位，选中本块。
		.CLOCK(i_clk),                          // 1 位，同步访问上升沿。
		.STANDBY(1'b0),                         // 1 位，关闭待机模式。
		.SLEEP(1'b0),                           // 1 位，关闭睡眠模式。
		.POWEROFF(1'b1),                        // 1 位，保持供电；拉低会丢失内容。
		.DATAOUT(o_word)                        // 16 位，读沿后的输出，写沿结果忽略。
	);
endmodule
```

## 输入与预期

保持片选，固定地址 3。全写 1234，读回，再用 MASKWREN=0010 写 00A0，最后应读到 12A4。

![本例时序](sb_spram256ka-timing.svg) · [WaveDrom 源文件](sb_spram256ka-timing.json)

[Lattice iCE40 UltraPlus 数据手册，SPRAM](https://www.latticesemi.com/-/media/LatticeSemi/Documents/DataSheets/iCE/FPGA-DS-02008-2-4-iCE40-UltraPlus-Family-Data-Sheet.ashx?document_id=51968#page=17)

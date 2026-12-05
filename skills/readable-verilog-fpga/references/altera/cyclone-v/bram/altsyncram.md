# altsyncram：配置单口同步存储器

**适用目标**　altera / Cyclone V / bram。M10K/MLAB 是资源名。用 RAM IP 或 `altsyncram` megafunction，查 Fitter 实际映射。

Quartus 的参数化存储宏。以 Cyclone V、256×16、A 口单时钟为例。M10K 是映射目标；换 MAX 10 核对 M9K，换 Agilex 7 时以目标版 IP Catalog 的 RAM 包装为准。

## 用途

通过 Quartus 参数化存储器明确深度、字宽和读输出寄存方式。适合需要稳定同步读时序、且要让软件或测试平台按同一地址表访问的设计。

## 端口与参数

| formal 或参数 | 类型 | 用法 |
|---|---|---|
| operation_mode | SINGLE_PORT | 只使用 A 口 |
| width_a、widthad_a、numwords_a | 16、8、256 | address_a 是字地址，8 位选 256 个字 |
| clock0、clocken0 | 入，各 1 位 | 本例上升沿使能 |
| address_a、data_a、wren_a | 入 8、16、1 | 写沿锁存地址和数据 |
| q_a、outdata_reg_a | 出 16、UNREGISTERED | 省去额外输出寄存级，访问仍使用同步地址 |
| byteena_a | 本例 1 位 | 整字写置 1；有 byte-enable 需求时相应配置 width_byteena_a |

## 接线与时序

业务接口按“有效访问沿后检查”定义时序。对同址读写有特定旧值或新值要求时，选择目标器件支持的 read_during_write_mode_port_a，或在外层显式旁路。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: altsyncram
// Module Name: altsyncram_example
// Description: Uses altsyncram for block RAM access.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: altsyncram.md
// Dependencies: altsyncram
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: altsyncram
// 模块名称: altsyncram_example
// 模块说明: 通过 Quartus 参数化存储器明确深度、字宽和读输出寄存方式。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: altsyncram.md
// 依赖文件: altsyncram
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module altsyncram_example
(
	//----------------时钟与复位----------------//
	input wire i_clk,                           // clock0：A 口访问时钟，上升沿采样

	//----------------存储器访问----------------//
	input wire [7:0] i_addr,                    // address_a：8 位字地址，不含字节偏移
	input wire [15:0] i_data,                   // data_a：16 位待写数据
	input wire i_we,                            // wren_a：上升沿为高时执行写入
	output wire [15:0] o_q                      // q_a：16 位同步读结果
);

	//--------------模块实例化区域--------------//
	// 16 位整字写；示例不依赖写入沿的 q_a。
	altsyncram #(
		.operation_mode("SINGLE_PORT"),         // 参数，选择单端口 RAM，仅使用 A 口。
		.width_a(16),                           // 参数，每个逻辑字宽 16 位。
		.widthad_a(8),                          // 参数，8 位字地址，覆盖 256 个位置。
		.numwords_a(256),                       // 参数，本配置分配 256 个字。
		.outdata_reg_a("UNREGISTERED"),         // 参数，不增加输出寄存级，同步地址路径仍有效。
		.intended_device_family("Cyclone V")    // 参数，按工程所选系列生成和映射 RAM。
	)u_words(
		.clock0(i_clk),                         // 1 位，A 口访问时钟，上升沿采样。
		.clocken0(1'b1),                        // 1 位，时钟使能恒高。
		.address_a(i_addr),                     // 8 位，8 位字地址，不含字节偏移。
		.data_a(i_data),                        // 16 位，16 位待写数据。
		.wren_a(i_we),                          // 1 位，上升沿为高时执行写入。
		.rden_a(1'b1),                          // 1 位，保持读使能，独立读周期检查结果。
		.byteena_a(1'b1),                       // 1 位，单个整字 lane 恒使能。
		.q_a(o_q)                               // 16 位，16 位同步读结果。
	);
endmodule
```

## 输入与预期

![本例时序](altsyncram-timing.svg)

[WaveDrom 源文件](altsyncram-timing.json)

两次写入不同字，再在有效读沿后取样；写期间的输出省略。

用两个写沿将地址 0x03、0x04 写为 0x1234、0xABCD。随后两读沿按地址 04、03 取值，应依次得到 ABCD、1234。单独检查 Fitter 报告确实使用片内存储；分布式 RAM 和块 RAM 的同址行为可能不同。

[Cyclone V 嵌入存储功能](https://docs.altera.com/r/docs/683375/current/cyclone-v-device-handbook-volume-1-device-interfaces-and-integration/embedded-memory-features) · [Quartus 仿真库](https://docs.altera.com/r/docs/683080/23.1/intel-quartus-prime-standard-edition-user-guide-third-party-simulation/the-intel-quartus-prime-simulation-library)

### 本系列依据

- [Cyclone V 嵌入存储](https://docs.altera.com/r/docs/683375/current/cyclone-v-device-handbook-volume-1-device-interfaces-and-integration/embedded-memory-features)
- [Cyclone V 器件手册](https://community.altera.com/t5/s/jgyke29768/attachments/jgyke29768/fpga-device/81205/1/cyclone5_handbook.pdf)
- [Cyclone V GX/GT/SX/ST 收发器表](https://docs.altera.com/r/docs/683801/current/cyclone-v-device-datasheet/transceiver-specifications-for-cyclone-v-gx-gt-sx-and-st-devices)

# ECP5 DP16KD：把 1K×18 逻辑双口接到按位命名的 EBR

**适用目标**　lattice / ECP5UM5G / bram。物理 EBR 原语 `DP16KD`，18 Kbit；按数据宽度核对地址线、复位方式和 CS 编码。

一个 EBR 物理容量为 18 Kbit。RAM_DP_TRUE 生成器的并行总线与原语 HDL 声明的分位 formal 不同。例子用 A 访问、B 独立读，设计先设置两端均为 18 位，额外输出寄存关闭。

## 用途

用 ECP5 的 EBR 存放可按地址同步读写的数据。适合需要 1024 × 18 片内存储、并希望显式控制两个 9 位 lane 的设计；本例使用 A 口完成整字访问。

## 端口与参数

| 用途 | 生成器概念 | 原语接线要点 |
|---|---|---|
| 字地址 | 用户各 10 位 | 原语 ADA13…ADA0 / ADB13…ADB0 是独立 formals，按 IP 生成器的宽度/使能映射拼入 |
| 数据 | DataA/QA 等各 18 位 | DIA0…DIA17、DOA0…DOA17；检查最低位和最高位 |
| 片选 | 3 位 | CSA0…CSA2 与 CSDECODE_A 的静态值匹配；B 口独立 |
| 访问与寄存 | ClockA、ClockEnA、WEA | 对应 CLKA、CEA、WEA；OCEA 控制输出寄存 |
| 模式 | REGMODE_A、WRITEMODE_A | NOREG 省去附加输出级；同址模式要与 IP 输出一致 |

## 接线与时序

A 口按 1024 × 18 读写，B 口停用。ADA0 和 ADA1 都置高以写入整个字。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。其中`q` 对应 `o_read_data`。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: DP16KD
// Module Name: dp16kd_example
// Description: Uses DP16KD for block RAM access.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: DP16KD.md
// Dependencies: DP16KD
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: DP16KD
// 模块名称: dp16kd_example
// 模块说明: 用 ECP5 的 EBR 存放可按地址同步读写的数据。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: DP16KD.md
// 依赖文件: DP16KD
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module dp16kd_example
(
	//----------------时钟与复位----------------//
	input wire i_clk,                           // CLKA：访问时钟

	//----------------存储器访问----------------//
	input wire i_enable,                        // CEA：端口访问使能
	input wire i_write_enable,                  // WEA：写入选通
	input wire [9:0] i_addr,                    // 本次事务的访问地址
	input wire [17:0] i_write_data,             // 存储器写入数据
	output wire [17:0] o_read_data              // 存储器读出数据
);

	//--------------模块实例化区域--------------//
	// DP16KD：用 ECP5 的 EBR 存放可按地址同步读写的数据。
	DP16KD #(
		.DATA_WIDTH_A(18),                      // 参数，A 口采用 1024 × 18 组织。
		.DATA_WIDTH_B(18),                      // 参数，B 口采用 1024 × 18 组织。
		.REGMODE_A("NOREG"),                    // 参数，A 口旁路额外输出寄存级。
		.REGMODE_B("NOREG")                     // 参数，B 口旁路额外输出寄存级。
	)u_mem(
		.CLKA(i_clk),                           // 1 位，访问时钟。
		.CEA(i_enable),                         // 1 位，端口访问使能。
		.WEA(i_write_enable),                   // 1 位，写入选通。
		.OCEA(1'b1),                            // 1 位，允许输出更新。
		.RSTA(1'b0),                            // 1 位，输出复位无效。
		.CSA0(1'b0),                            // 1 位，匹配片选 000。
		.CSA1(1'b0),                            // 1 位，匹配片选 000。
		.CSA2(1'b0),                            // 1 位，匹配片选 000。
		.ADA0(1'b1),                            // 1 位，整字写同时开放两个 9 位 lane。
		.ADA1(1'b1),                            // 1 位，整字写同时开放两个 9 位 lane。
		.ADA2(1'b0),                            // 1 位，地址按 ×18 对齐。
		.ADA3(1'b0),                            // 1 位，地址按 ×18 对齐。
		.ADA4(i_addr[0]),                       // 1 位，字地址。
		.ADA5(i_addr[1]),                       // 1 位，字地址。
		.ADA6(i_addr[2]),                       // 1 位，字地址。
		.ADA7(i_addr[3]),                       // 1 位，字地址。
		.ADA8(i_addr[4]),                       // 1 位，字地址。
		.ADA9(i_addr[5]),                       // 1 位，字地址。
		.ADA10(i_addr[6]),                      // 1 位，字地址。
		.ADA11(i_addr[7]),                      // 1 位，字地址。
		.ADA12(i_addr[8]),                      // 1 位，字地址。
		.ADA13(i_addr[9]),                      // 1 位，字地址。
		.DIA0(i_write_data[0]),                 // 1 位，写数据第 0 位。
		.DIA1(i_write_data[1]),                 // 1 位，写数据第 1 位。
		.DIA2(i_write_data[2]),                 // 1 位，写数据第 2 位。
		.DIA3(i_write_data[3]),                 // 1 位，写数据第 3 位。
		.DIA4(i_write_data[4]),                 // 1 位，写数据第 4 位。
		.DIA5(i_write_data[5]),                 // 1 位，写数据第 5 位。
		.DIA6(i_write_data[6]),                 // 1 位，写数据第 6 位。
		.DIA7(i_write_data[7]),                 // 1 位，写数据第 7 位。
		.DIA8(i_write_data[8]),                 // 1 位，写数据第 8 位。
		.DIA9(i_write_data[9]),                 // 1 位，写数据第 9 位。
		.DIA10(i_write_data[10]),               // 1 位，写数据第 10 位。
		.DIA11(i_write_data[11]),               // 1 位，写数据第 11 位。
		.DIA12(i_write_data[12]),               // 1 位，写数据第 12 位。
		.DIA13(i_write_data[13]),               // 1 位，写数据第 13 位。
		.DIA14(i_write_data[14]),               // 1 位，写数据第 14 位。
		.DIA15(i_write_data[15]),               // 1 位，写数据第 15 位。
		.DIA16(i_write_data[16]),               // 1 位，写数据第 16 位。
		.DIA17(i_write_data[17]),               // 1 位，写数据第 17 位。
		.DOA0(o_read_data[0]),                  // 1 位，A 口读数据第 0 位。
		.DOA1(o_read_data[1]),                  // 1 位，A 口读数据第 1 位。
		.DOA2(o_read_data[2]),                  // 1 位，A 口读数据第 2 位。
		.DOA3(o_read_data[3]),                  // 1 位，A 口读数据第 3 位。
		.DOA4(o_read_data[4]),                  // 1 位，A 口读数据第 4 位。
		.DOA5(o_read_data[5]),                  // 1 位，A 口读数据第 5 位。
		.DOA6(o_read_data[6]),                  // 1 位，A 口读数据第 6 位。
		.DOA7(o_read_data[7]),                  // 1 位，A 口读数据第 7 位。
		.DOA8(o_read_data[8]),                  // 1 位，A 口读数据第 8 位。
		.DOA9(o_read_data[9]),                  // 1 位，A 口读数据第 9 位。
		.DOA10(o_read_data[10]),                // 1 位，A 口读数据第 10 位。
		.DOA11(o_read_data[11]),                // 1 位，A 口读数据第 11 位。
		.DOA12(o_read_data[12]),                // 1 位，A 口读数据第 12 位。
		.DOA13(o_read_data[13]),                // 1 位，A 口读数据第 13 位。
		.DOA14(o_read_data[14]),                // 1 位，A 口读数据第 14 位。
		.DOA15(o_read_data[15]),                // 1 位，A 口读数据第 15 位。
		.DOA16(o_read_data[16]),                // 1 位，A 口读数据第 16 位。
		.DOA17(o_read_data[17]),                // 1 位，A 口读数据第 17 位。
		.CLKB(i_clk),                           // 1 位，访问时钟。
		.CEB(1'b0),                             // 1 位，端口访问使能。
		.WEB(1'b0),                             // 1 位，写入选通。
		.OCEB(1'b1),                            // 1 位，允许输出更新。
		.RSTB(1'b0),                            // 1 位，输出复位无效。
		.CSB0(1'b0),                            // 1 位，B 口停用。
		.CSB1(1'b0),                            // 1 位，B 口停用。
		.CSB2(1'b0),                            // 1 位，B 口停用。
		.ADB0(1'b0),                            // 1 位，B 口停用。
		.ADB1(1'b0),                            // 1 位，B 口停用。
		.ADB2(1'b0),                            // 1 位，B 口停用。
		.ADB3(1'b0),                            // 1 位，B 口停用。
		.ADB4(1'b0),                            // 1 位，B 口停用。
		.ADB5(1'b0),                            // 1 位，B 口停用。
		.ADB6(1'b0),                            // 1 位，B 口停用。
		.ADB7(1'b0),                            // 1 位，B 口停用。
		.ADB8(1'b0),                            // 1 位，B 口停用。
		.ADB9(1'b0),                            // 1 位，B 口停用。
		.ADB10(1'b0),                           // 1 位，B 口停用。
		.ADB11(1'b0),                           // 1 位，B 口停用。
		.ADB12(1'b0),                           // 1 位，B 口停用。
		.ADB13(1'b0),                           // 1 位，B 口停用。
		.DIB0(1'b0),                            // 1 位，B 口停用。
		.DIB1(1'b0),                            // 1 位，B 口停用。
		.DIB2(1'b0),                            // 1 位，B 口停用。
		.DIB3(1'b0),                            // 1 位，B 口停用。
		.DIB4(1'b0),                            // 1 位，B 口停用。
		.DIB5(1'b0),                            // 1 位，B 口停用。
		.DIB6(1'b0),                            // 1 位，B 口停用。
		.DIB7(1'b0),                            // 1 位，B 口停用。
		.DIB8(1'b0),                            // 1 位，B 口停用。
		.DIB9(1'b0),                            // 1 位，B 口停用。
		.DIB10(1'b0),                           // 1 位，B 口停用。
		.DIB11(1'b0),                           // 1 位，B 口停用。
		.DIB12(1'b0),                           // 1 位，B 口停用。
		.DIB13(1'b0),                           // 1 位，B 口停用。
		.DIB14(1'b0),                           // 1 位，B 口停用。
		.DIB15(1'b0),                           // 1 位，B 口停用。
		.DIB16(1'b0),                           // 1 位，B 口停用。
		.DIB17(1'b0),                           // 1 位，B 口停用。
		.DOB0(),                                // 1 位，B 口读数据第 0 位。
		.DOB1(),                                // 1 位，B 口读数据第 1 位。
		.DOB2(),                                // 1 位，B 口读数据第 2 位。
		.DOB3(),                                // 1 位，B 口读数据第 3 位。
		.DOB4(),                                // 1 位，B 口读数据第 4 位。
		.DOB5(),                                // 1 位，B 口读数据第 5 位。
		.DOB6(),                                // 1 位，B 口读数据第 6 位。
		.DOB7(),                                // 1 位，B 口读数据第 7 位。
		.DOB8(),                                // 1 位，B 口读数据第 8 位。
		.DOB9(),                                // 1 位，B 口读数据第 9 位。
		.DOB10(),                               // 1 位，B 口读数据第 10 位。
		.DOB11(),                               // 1 位，B 口读数据第 11 位。
		.DOB12(),                               // 1 位，B 口读数据第 12 位。
		.DOB13(),                               // 1 位，B 口读数据第 13 位。
		.DOB14(),                               // 1 位，B 口读数据第 14 位。
		.DOB15(),                               // 1 位，B 口读数据第 15 位。
		.DOB16(),                               // 1 位，B 口读数据第 16 位。
		.DOB17()                                // 1 位，B 口读数据第 17 位。
	);
endmodule
```

## 输入与预期

![本例时序](dp16kd-timing.svg)

[WaveDrom 源文件](dp16kd-timing.json)

两次写入不同字，再在有效读沿后取样；写期间的输出省略。

A 写地址 0=0x20001、地址 1=0x15554；B 避开 A 的写沿，先读 1 后读 0。最高位及最低位刻意不同，可以发现数据切片和字地址接反。切到 OUTREG 后再对齐读 valid；禁止把异步双写冲突结果作为确定预期。

[Lattice ECP5 Memory User Guide §4.3](https://media.latticesemi.com/-/media/LatticeSemi/Documents/ApplicationNotes/EH/FPGA-TN-02204-1-6-ECP5-and-ECP5-5G-Memory-Usage-Guide.ashx?document_id=50466)

### 本系列依据

- [ECP5 器件资源矩阵](https://www.latticesemi.com/Products/FPGAandCPLD/ECP5)
- [ECP5 存储与 FIFO_DC 指南](https://media.latticesemi.com/-/media/LatticeSemi/Documents/ApplicationNotes/EH/FPGA-TN-02204-1-6-ECP5-and-ECP5-5G-Memory-Usage-Guide.ashx?document_id=50466)
- [GitHub · Yosys ECP5 硬块声明](https://github.com/YosysHQ/yosys/blob/main/techlibs/lattice/cells_bb_ecp5.v)

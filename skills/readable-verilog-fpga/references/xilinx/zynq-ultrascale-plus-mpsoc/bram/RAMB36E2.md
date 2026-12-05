# RAMB36E2 与 RAMB36E5：同为 1K×36 时地址接线不同

**适用目标**　xilinx / Zynq UltraScale+ MPSoC / bram。`RAMB36E2`；仅在含 UltraRAM 的型号选 `URAM288`，先核对使用量与级联时序。

UltraScale/UltraScale+ 使用 E2；Versal AI Core 使用 E5。本例启用 A 口，按 1024 × 36 配置，B 口停用。36 位由 32 位数据和 4 位 parity 构成；不要依据宏名只改末尾代号。

## 用途

在一个 36 Kbit 块 RAM 中保存按地址读写的字。适合需要独立字节写使能的片内缓冲区；采用 32 位用户数据时，可按文中的接法处理四个校验位。

## 端口与参数

| formal/配置 | RAMB36E2 | RAMB36E5 |
|---|---|---|
| ADDRARDADDR、ADDRBWRADDR | 15 位物理地址，×36 用 [14:5] | 12 位物理地址，×36 用 [11:2] |
| DINADIN、DOUTADOUT | 各 32 位 | 各 32 位 |
| DINPADINP、DOUTPADOUTP | 各 4 位 | 各 4 位 |
| WEA | 4 位 | 4 位，每 lane 对应 8 位数据和 1 位 parity |
| WEBWE | 8 位物理引脚 | 9 位物理引脚，按端口模式选有效位 |
| 输出寄存/复位 | 用 DOA_REG、REGCEAREGCE 组合 | 核对 E5 模式和新增 ARST_A/B 的连线 |

## 接线与时序

A 口每字 4 个字节及对应的校验位，校验输入固定为零；B 口停用。E2 物理地址为 15 位，字地址左移 5 位。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。其中`q` 对应 `o_read_data`。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: RAMB36E2
// Module Name: ramb36e2_example
// Description: Uses RAMB36E2 for block RAM access.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: RAMB36E2.md
// Dependencies: RAMB36E2
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: RAMB36E2
// 模块名称: ramb36e2_example
// 模块说明: 在一个 36 Kbit 块 RAM 中保存按地址读写的字。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: RAMB36E2.md
// 依赖文件: RAMB36E2
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module ramb36e2_example
(
	//----------------时钟与复位----------------//
	input wire i_clk,                           // CLKARDCLK：A 口时钟

	//----------------存储器访问----------------//
	input wire i_enable,                        // ENARDEN：使能读写访问
	input wire [3:0] i_write_enable,            // WEA：各位置 1 写入对应字节
	input wire [9:0] i_addr,                    // 本次事务的访问地址
	input wire [31:0] i_write_data,             // DINADIN：四个字节待写数据
	output wire [31:0] o_read_data              // DOUTADOUT：同步读出的用户字
);

	//--------------模块实例化区域--------------//
	// RAMB36E2：在一个 36 Kbit 块 RAM 中保存按地址读写的字。
	RAMB36E2 #(
		.READ_WIDTH_A(36),                      // 参数，读出 32 位数据及 4 位校验。
		.WRITE_WIDTH_A(36),                     // 参数，四个 lane 分别写 8 位数据和 1 位校验。
		.READ_WIDTH_B(0),                       // 参数，禁用 B 口读数据。
		.WRITE_WIDTH_B(0),                      // 参数，禁用 B 口写数据。
		.DOA_REG(0),                            // 参数，旁路额外读输出寄存器。
		.WRITE_MODE_A("READ_FIRST")             // 参数，同址写入时输出旧字。
	)u_mem(
		.CASDOUTA(),                            // 32 位，本例禁用级联。
		.CASDOUTB(),                            // 32 位，本例禁用级联。
		.CASDOUTPA(),                           // 4 位，本例禁用级联。
		.CASDOUTPB(),                           // 4 位，本例禁用级联。
		.CASOUTDBITERR(),                       // 1 位，本例禁用级联。
		.CASOUTSBITERR(),                       // 1 位，本例禁用级联。
		.DBITERR(),                             // 1 位，本例忽略该输出。
		.DOUTADOUT(o_read_data),                // 32 位，同步读出的用户字。
		.DOUTBDOUT(),                           // 32 位，本例忽略该输出。
		.DOUTPADOUTP(),                         // 4 位，本例忽略该输出。
		.DOUTPBDOUTP(),                         // 4 位，本例忽略该输出。
		.ECCPARITY(),                           // 8 位，本例忽略该输出。
		.RDADDRECC(),                           // 9 位，本例忽略该输出。
		.SBITERR(),                             // 1 位，本例忽略该输出。
		.ADDRARDADDR({i_addr, 5'b0}),           // 15 位，高十位选择用户字。
		.ADDRBWRADDR(15'b0),                    // 15 位，固定为零，关闭相应控制或将未用数据位清零。
		.ADDRENA(1'b1),                         // 1 位，允许 A 地址更新。
		.ADDRENB(1'b0),                         // 1 位，固定为零，关闭相应控制或将未用数据位清零。
		.CASDIMUXA(1'b0),                       // 1 位，本例禁用级联。
		.CASDIMUXB(1'b0),                       // 1 位，本例禁用级联。
		.CASDINA(32'b0),                        // 32 位，本例禁用级联。
		.CASDINB(32'b0),                        // 32 位，本例禁用级联。
		.CASDINPA(4'b0),                        // 4 位，本例禁用级联。
		.CASDINPB(4'b0),                        // 4 位，本例禁用级联。
		.CASDOMUXA(1'b0),                       // 1 位，本例禁用级联。
		.CASDOMUXB(1'b0),                       // 1 位，本例禁用级联。
		.CASDOMUXEN_A(1'b0),                    // 1 位，本例禁用级联。
		.CASDOMUXEN_B(1'b0),                    // 1 位，本例禁用级联。
		.CASINDBITERR(1'b0),                    // 1 位，本例禁用级联。
		.CASINSBITERR(1'b0),                    // 1 位，本例禁用级联。
		.CASOREGIMUXA(1'b0),                    // 1 位，本例禁用级联。
		.CASOREGIMUXB(1'b0),                    // 1 位，本例禁用级联。
		.CASOREGIMUXEN_A(1'b0),                 // 1 位，本例禁用级联。
		.CASOREGIMUXEN_B(1'b0),                 // 1 位，本例禁用级联。
		.CLKARDCLK(i_clk),                      // 1 位，A 口时钟。
		.CLKBWRCLK(i_clk),                      // 1 位，停用的 B 口沿用同一时钟。
		.DINADIN(i_write_data),                 // 32 位，四个字节待写数据。
		.DINBDIN(32'b0),                        // 32 位，固定为零，关闭相应控制或将未用数据位清零。
		.DINPADINP(4'b0),                       // 4 位，固定为零，关闭相应控制或将未用数据位清零。
		.DINPBDINP(4'b0),                       // 4 位，固定为零，关闭相应控制或将未用数据位清零。
		.ECCPIPECE(1'b0),                       // 1 位，本例不启用 ECC 注错或流水。
		.ENARDEN(i_enable),                     // 1 位，使能读写访问。
		.ENBWREN(1'b0),                         // 1 位，固定为零，关闭相应控制或将未用数据位清零。
		.INJECTDBITERR(1'b0),                   // 1 位，本例不启用 ECC 注错或流水。
		.INJECTSBITERR(1'b0),                   // 1 位，本例不启用 ECC 注错或流水。
		.REGCEAREGCE(1'b1),                     // 1 位，A 口输出级允许更新。
		.REGCEB(1'b0),                          // 1 位，固定为零，关闭相应控制或将未用数据位清零。
		.RSTRAMARSTRAM(1'b0),                   // 1 位，固定为零，关闭相应控制或将未用数据位清零。
		.RSTRAMB(1'b0),                         // 1 位，固定为零，关闭相应控制或将未用数据位清零。
		.RSTREGARSTREG(1'b0),                   // 1 位，固定为零，关闭相应控制或将未用数据位清零。
		.RSTREGB(1'b0),                         // 1 位，固定为零，关闭相应控制或将未用数据位清零。
		.SLEEP(1'b0),                           // 1 位，禁用休眠。
		.WEA(i_write_enable),                   // 4 位，各位置 1 写入对应字节。
		.WEBWE(8'b0)                            // 8 位，固定为零，关闭相应控制或将未用数据位清零。
	);
endmodule
```

## 输入与预期

![本例时序](ramb36e2-timing.svg)

[WaveDrom 源文件](ramb36e2-timing.json)

两次写入不同字，再在有效读沿后取样；写期间的输出省略。

先对字 0 和 1 写入互补的 32 位数并读回。再对字 1 只开 WEA[2]，检查 q[23:16] 更新、其余三个字节保持。本例的校验输入均固定为零。若 E5 只测零地址，错误照抄 E2 的移位也可能通过测试。

[AMD Versal 地址映射表](https://docs.amd.com/r/en-US/am007-versal-memory/Address-Bus-ADDRARDADDR-and-ADDRBWRADDR) · [UG974 RAMB36E2](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries/RAMB36E2)；formal 已对照 Vivado 2024.1 两份 UNISIM 声明。

### 本系列依据

- [UG974 器件库](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries)
- [AMD UNISIM RAMB36E2 声明](https://github.com/Xilinx/XilinxUnisimLibrary/blob/master/verilog/src/unisims/RAMB36E2.v)

# GTP_DRM36K_E1 的 36 位数据与字节使能

**适用目标**　pangomicro / Logos2 / bram。`GTP_DRM36K_E1`。一个 36 Kb 块可按手册分成两个 18 Kb 存储单元。

本例的地址、写使能和端口常量已按当前系列展开。

## 用途

将按地址访问的数据保存在片内 36 Kbit 块 RAM 中。适合一端持续更新、另一端按独立地址读出的缓冲区；本例用两个 9 位写使能分别更新一个 18 位字的高、低半字。

## 端口与参数

| 用途 | DRM18K | DRM36K_E1 |
|---|---|---|
| 时钟/端口使能 | CLKA、CEA | CLKA、CEA |
| 字地址 | ADDRA[13:0] | ADDRA[15:0] |
| 输入/输出数据 | DIA/DOA 各 18 位 | DIA/DOA 各 36 位 |
| 写入 | WEA 1 位 | WEA 1 位，以及 BWEA[7:0]；B 口 BWEB[3:0]，按实际模式选有效位 |
| 地址保持 | ADDRA_HOLD | ADDRA_HOLD |
| 片选 | CSA[2:0] 与 CSA_MASK 匹配 | 按 36K 模式表连接 CSA 和掩码 |
| 读输出 | DOA_REG、ORCEA、RSTA | 另有 RSTA_VAL、ECC 与级联静态配置 |

## 接线与时序

真双口 2048 × 18，A 写、B 读，同一上升沿采样，两口旁路额外输出寄存级。每个字由两个 9 位 lane 组成。A、B 同周期访问时应避开同址写读。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。其中`we` 对应 `i_write_enable`、`din` 对应 `i_write_data`、`q` 对应 `o_read_data`。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_DRM36K_E1
// Module Name: gtp_drm36k_e1_example
// Description: Uses GTP_DRM36K_E1 for block RAM access.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_DRM36K_E1.md
// Dependencies: GTP_DRM36K_E1
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_DRM36K_E1
// 模块名称: gtp_drm36k_e1_example
// 模块说明: 将按地址访问的数据保存在片内 36 Kbit 块 RAM 中。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_DRM36K_E1.md
// 依赖文件: GTP_DRM36K_E1
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_drm36k_e1_example
(
	//----------------时钟与复位----------------//
	input wire i_clk,                           // CLKA：同源访问时钟

	//---------------存储器 A 端口--------------//
	input wire i_en_a,                          // CEA：A 口访问使能

	//---------------存储器 B 端口--------------//
	input wire i_en_b,                          // CEB：B 口访问使能

	//----------------存储器访问----------------//
	input wire [1:0] i_write_enable,            // 更新所选地址的写选通

	//---------------存储器 A 端口--------------//
	input wire [10:0] i_a_addr,                 // A 端口字地址

	//---------------存储器 B 端口--------------//
	input wire [10:0] i_b_addr,                 // B 端口字地址

	//----------------存储器访问----------------//
	input wire [17:0] i_write_data,             // 存储器写入数据

	//----------------时钟与复位----------------//
	input wire i_reset,                         // RSTA：同步复位输出，保留存储内容

	//----------------存储器访问----------------//
	output wire [17:0] o_read_data              // 存储器读出数据
);

	//-----------------其他信号-----------------//
	// 保留物理读口位宽，以便取出有效载荷。
	wire [35:0] read_bus;                       // 取位前的原语读数据

	//---------------输出信号连线---------------//
	// 将物理读口的低 18 位送到用户侧。
	assign o_read_data = read_bus[17:0];

	//--------------模块实例化区域--------------//
	// GTP_DRM36K_E1：将按地址访问的数据保存在片内 36 Kbit 块 RAM 中。
	GTP_DRM36K_E1 #(
		.RAM_MODE("TRUE_DUAL_PORT"),            // 参数，两端口分别寻址，A 写、B 读。
		.DATA_WIDTH_A(18),                      // 参数，A 口每字两个 9 位 lane。
		.WRITE_MODE_A("NORMAL_WRITE"),          // 参数，A 口使用普通写模式。
		.DOA_REG(0),                            // 参数，A 口旁路额外输出寄存级。
		.CSA_MASK(3'b000),                      // 参数，A 口片选匹配 000。
		.DATA_WIDTH_B(18),                      // 参数，B 口每字两个 9 位 lane。
		.WRITE_MODE_B("NORMAL_WRITE"),          // 参数，B 口使用普通写模式。
		.DOB_REG(0),                            // 参数，B 口旁路额外输出寄存级。
		.CSB_MASK(3'b000),                      // 参数，B 口片选匹配 000。
		.RST_TYPE("SYNC"),                      // 参数，时钟上升沿采样输出复位。
		.RAM_CASCADE("NONE"),                   // 参数，单块独立寻址。
		.ECC_READ_EN("FALSE"),                  // 参数，关闭读纠错。
		.ECC_WRITE_EN("FALSE")                  // 参数，关闭写校验编码。
	)u_mem(
		.DOA(),                                 // 36 位，A 口读结果悬空。
		.DOB(read_bus),                         // 36 位，B 口读出有效低 18 位。
		.DIA({18'b0, i_write_data}),            // 36 位，A 口输入两个 9 位 lane。
		.DIB(36'b0),                            // 36 位，只读 B 口写数据固定为零。
		.ADDRA({1'b1, i_a_addr, 4'b0}),         // 16 位，字地址按 ×18 对齐。最高位置 1。
		.ADDRB({1'b1, i_b_addr, 4'b0}),         // 16 位，字地址按 ×18 对齐。最高位置 1。
		.ADDRA_HOLD(1'b0),                      // 1 位，允许每次访问更新地址。
		.ADDRB_HOLD(1'b0),                      // 1 位，允许每次访问更新地址。
		.CSA(3'b0),                             // 3 位，匹配本端口的零片选掩码。
		.CSB(3'b0),                             // 3 位，匹配本端口的零片选掩码。
		.BWEA({6'b0, i_write_enable}),          // 8 位，低两位分别更新 [8:0] 和 [17:9]。
		.BWEB(4'b0),                            // 4 位，B 口禁止写入。
		.CLKA(i_clk),                           // 1 位，同源访问时钟。
		.CLKB(i_clk),                           // 1 位，同源访问时钟。
		.CEA(i_en_a),                           // 1 位，A 口访问使能。
		.CEB(i_en_b),                           // 1 位，B 口访问使能。
		.WEA(|i_write_enable),                  // 1 位，选中任一 lane 即写。
		.WEB(1'b0),                             // 1 位，B 口仅执行读操作。
		.ORCEA(1'b1),                           // 1 位，允许输出更新。
		.ORCEB(1'b1),                           // 1 位，允许输出更新。
		.RSTA(i_reset),                         // 1 位，同步复位输出，保留存储内容。
		.RSTB(i_reset),                         // 1 位，同步复位输出，保留存储内容。
		.CINA(1'b0),                            // 1 位，独立块关闭级联。
		.CINB(1'b0),                            // 1 位，独立块关闭级联。
		.INJECT_SBITERR(1'b0),                  // 1 位，ECC 关闭，不注入错误。
		.INJECT_DBITERR(1'b0),                  // 1 位，ECC 关闭，不注入错误。
		.ECC_SBITERR(),                         // 1 位，ECC 关闭，状态输出悬空。
		.ECC_DBITERR(),                         // 1 位，ECC 关闭，状态输出悬空。
		.ECC_RDADDR(),                          // 9 位，ECC 关闭，状态输出悬空。
		.ECC_PARITY(),                          // 8 位，ECC 关闭，状态输出悬空。
		.COUTA(),                               // 1 位，独立块关闭级联。
		.COUTB()                                // 1 位，独立块关闭级联。
	);
endmodule
```

## 输入与预期

PDS《DRM Based RAM IP》UG041002 第 21 页图 2-2 的 Normal Write 行为用 WaveDrom 重绘。先读 A0，随后写同址；该写沿 DOA 保持上次读结果，下一个读沿才显示 A1。此图说明原语 A 口的输出规则，下面的模块将 DOA 悬空并通过 B 口验收数据。

![Normal Write · A 口](normal-write-port-a.svg)

[WaveDrom 源文件](normal-write-port-a.json)

![本例时序](gtp_drm36k_e1-timing.svg)

[WaveDrom 源文件](gtp_drm36k_e1-timing.json)

同一时钟上升沿，q 在沿后取样。 对照 PDS《DRM Based RAM IP》UG041002 第 21 页图 2-2（Normal Write、无额外输出寄存）。图中以本例独立的 B 口检查存储内容。

对用户字地址 0、1、2 分别写 18'h12345、18'h2AAAA、18'h00003，再在独立读沿逆序读回。端口使能停一拍，用 scoreboard 只在有效读拍检查。双口同址写需要仲裁；36K 的 byte enable/级联/ECC 打开后要单独覆盖局部写和错误码。

[Logos DRM 指南](https://pangomicro.com/en/uploads/13549826_1711095796.pdf) · [Logos2 原语指南](https://www.pangomicro.com/en/uploads/67142089_1729131824.pdf)

### 本系列依据

- [Logos2 GTP 分类与 FIFO18K_E1](https://www.pangomicro.com/en/uploads/67142089_1729131824.pdf)
- [Logos2 数据手册](https://www.pangomicro.com/en/uploads/13964872_1729131653.pdf)
- [PG2L/PG2T DDR 引脚表](https://www.pangomicro.com/en/uploads/17503246_1729499157.pdf)

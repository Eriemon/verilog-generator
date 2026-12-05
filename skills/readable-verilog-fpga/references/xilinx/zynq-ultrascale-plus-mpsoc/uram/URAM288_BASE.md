# URAM288_BASE

**适用目标**　xilinx/zynq-ultrascale-plus-mpsoc / uram。

单块 UltraRAM 的 4096 × 72 同步 RAM，使用 A 口。选片时在器件资源表核对 UltraRAM 数量大于零。本配置整字写入，避免混用不同 BWE_MODE 的分组规则。

## 用途

将大容量字缓存映射到 UltraRAM。适合含 UltraRAM 的器件上需要 4096 × 72 同步存储的场合，例如缓存宽数据流的一段帧数据。

## 完整示例

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: URAM288_BASE
// Module Name: uram288_base_example
// Description: Uses URAM288_BASE for UltraRAM access.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: URAM288_BASE.md
// Dependencies: URAM288_BASE
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: URAM288_BASE
// 模块名称: uram288_base_example
// 模块说明: 将大容量字缓存映射到 UltraRAM。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: URAM288_BASE.md
// 依赖文件: URAM288_BASE
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module uram288_base_example
(
	//----------------时钟与复位----------------//
	input wire i_clk,                           // CLK：两端口共用访问时钟

	//----------------存储器访问----------------//
	input wire i_enable,                        // EN_A：A 端口读写使能
	input wire i_write,                         // RDB_WR_A：高写、低读
	input wire [11:0] i_addr,                   // 本次事务的访问地址
	input wire [71:0] i_word,                   // DIN_A：写入的完整 72 位数据
	output wire [71:0] o_word                   // DOUT_A：A 口同步读出的完整字
);

	//--------------模块实例化区域--------------//
	// URAM288_BASE：将大容量字缓存映射到 UltraRAM。
	URAM288_BASE #(
		.IREG_PRE_A("FALSE"),                   // 参数，旁路输入流水级。
		.OREG_A("FALSE"),                       // 参数，旁路可选输出寄存。
		.EN_ECC_WR_A("FALSE"),                  // 参数，保留 72 位用户载荷。
		.EN_ECC_RD_A("FALSE")                   // 参数，读出原始字。
	)u_core(
		.DBITERR_A(),                           // 1 位，未用的状态或 B 口输出。
		.DBITERR_B(),                           // 1 位，未用的状态或 B 口输出。
		.DOUT_A(o_word),                        // 72 位，A 口同步读出的完整字。
		.DOUT_B(),                              // 72 位，未用的状态或 B 口输出。
		.SBITERR_A(),                           // 1 位，未用的状态或 B 口输出。
		.SBITERR_B(),                           // 1 位，未用的状态或 B 口输出。
		.ADDR_A({11'b0, i_addr}),               // 23 位，低 12 位选择单块内的字地址。
		.ADDR_B(23'b0),                         // 23 位，B 口停止访问。
		.BWE_A(9'h1FF),                         // 9 位，写周期开放全部写入位组。
		.BWE_B(9'b0),                           // 9 位，B 口停止访问。
		.CLK(i_clk),                            // 1 位，两端口共用访问时钟。
		.DIN_A(i_word),                         // 72 位，写入的完整 72 位数据。
		.DIN_B(72'b0),                          // 72 位，B 口停止访问。
		.EN_A(i_enable),                        // 1 位，A 端口读写使能。
		.EN_B(1'b0),                            // 1 位，B 口停止访问。
		.INJECT_DBITERR_A(1'b0),                // 1 位，关闭休眠、复位、额外寄存使能或错误注入。
		.INJECT_DBITERR_B(1'b0),                // 1 位，B 口停止访问。
		.INJECT_SBITERR_A(1'b0),                // 1 位，关闭休眠、复位、额外寄存使能或错误注入。
		.INJECT_SBITERR_B(1'b0),                // 1 位，B 口停止访问。
		.OREG_CE_A(1'b0),                       // 1 位，关闭休眠、复位、额外寄存使能或错误注入。
		.OREG_CE_B(1'b0),                       // 1 位，B 口停止访问。
		.OREG_ECC_CE_A(1'b0),                   // 1 位，关闭休眠、复位、额外寄存使能或错误注入。
		.OREG_ECC_CE_B(1'b0),                   // 1 位，B 口停止访问。
		.RDB_WR_A(i_write),                     // 1 位，高写、低读。
		.RDB_WR_B(1'b0),                        // 1 位，B 口停止访问。
		.RST_A(1'b0),                           // 1 位，关闭休眠、复位、额外寄存使能或错误注入。
		.RST_B(1'b0),                           // 1 位，B 口停止访问。
		.SLEEP(1'b0)                            // 1 位，关闭休眠、复位、额外寄存使能或错误注入。
	);
endmodule
```

## 输入与预期

对地址 0、4095 先写不同的 72 位数据，再逆序读取。本图在读上升沿后观察输出，用高位非零的字检查数据宽度。

![本例时序](uram288_base-timing.svg) · [WaveDrom 源文件](uram288_base-timing.json)

[AMD UG974，URAM288_BASE 端口及参数](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries/URAM288_BASE)

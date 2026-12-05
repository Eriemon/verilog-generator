# Gowin SP：单端口 BSRAM 的字地址与写掩码

**适用目标**　gowin / GW1NSR / bram。BSRAM 的 `SP`、`SDP`、`DP` 是不同端口模式，`DPX9` 涉及 9 位组织，核对选定密度是否提供。

GW1N/GW2A 的 B-SRAM 示例取 BIT_WIDTH=8，为 2048×8、同一时钟访问。更宽的模式还会将低地址位用于 byte enable，不能把本例拼接原样用于所有宽度。

## 用途

用 Gowin 的单端口块 RAM 存放按字寻址的数据。适合访问端可以轮流读写的缓存；本例将逻辑字地址对齐到所选物理位宽。

## 端口与参数

| formal 或参数 | 方向/设置 | 使用方法 |
|---|---|---|
| AD | 入 14 | 8 位模式字地址 [10:0] 送 AD[13:3] |
| DI、DO | 入/出，各 32 位 | 8 位模式用低 8 位 |
| BLKSEL、BLK_SEL | 入 3、参数 3 位 | 正常访问时二者匹配 |
| CLK、CE、WRE | 入，各 1 | 使能时上升沿读或写 |
| OCE、RESET | 入，各 1 | OCE 控制额外输出寄存级；RESET 复位输出 |
| READ_MODE、WRITE_MODE | 0、0 | 省去输出流水，例子只在独立读周期检查输出 |

## 接线与时序

先选 RAM 模式再算物理地址。字 1 的 AD 为 14'h0008，若将字地址直接送 AD，地址 0 和 1 可能访问同一字。9 位组织使用 SPX9 对应模板。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: SP
// Module Name: sp_example
// Description: Uses SP for block RAM access.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: SP.md
// Dependencies: SP
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: SP
// 模块名称: sp_example
// 模块说明: 用 Gowin 的单端口块 RAM 存放按字寻址的数据。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: SP.md
// 依赖文件: SP
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module sp_example
(
	//----------------时钟与复位----------------//
	input wire i_clk,                           // CLK：上升沿进行同步存取

	//----------------存储器访问----------------//
	input wire i_enable,                        // CE：访问使能，为低时不接受新的读写
	input wire i_write_enable,                  // WRE：为高写，为低读
	input wire [10:0] i_word_addr,              // 按逻辑字寻址的地址
	input wire [7:0] i_wr_data,                 // 写请求提交的数据
	output wire [7:0] o_rd_data                 // 读通路返回的数据
);

	//-----------------其他信号-----------------//
	// 单个 8 位字对应 8 个物理位地址。
	wire [31:0] q_bus;                          // 包含逻辑读出值的物理宽度总线

	//--------------模块实例化区域--------------//
	// SP：用 Gowin 的单端口块 RAM 存放按字寻址的数据。
	SP #(
		.BIT_WIDTH(8),                          // 参数，每字 8 位，对应 2048 字。
		.READ_MODE(1'b0),                       // 参数，关闭额外输出寄存级。
		.WRITE_MODE(2'b00),                     // 参数，写周期不请求新的有效读结果。
		.BLK_SEL(3'b000)                        // 参数，设置本块有效片选编码为 000。
	)u_words(
		.CLK(i_clk),                            // 1 位，上升沿进行同步存取。
		.CE(i_enable),                          // 1 位，访问使能，为低时不接受新的读写。
		.WRE(i_write_enable),                   // 1 位，为高写，为低读。
		.AD({i_word_addr, 3'b000}),             // 14 位，11 位字地址左移三位，匹配 8 位组织。
		.DI({24'b0, i_wr_data}),                // 32 位，将 8 位用户数据接 32 位物理输入低位。
		.DO(q_bus),                             // 32 位，32 位物理输出，本例读取低 8 位。
		.BLKSEL(3'b000),                        // 3 位，固定 000，与本块配置的 BLK_SEL 匹配。
		.OCE(1'b1),                             // 1 位，输出寄存器使能恒高。
		.RESET(1'b0)                            // 1 位，读通路复位固定无效。
	);

	//---------------输出信号连线---------------//
	// 从物理读总线截取逻辑数据字。
	assign o_rd_data = q_bus[7:0];
endmodule
```

## 输入与预期

![本例时序](sp-timing.svg)

[WaveDrom 源文件](sp-timing.json)

两次写入不同字，再在有效读沿后取样；写期间的输出省略。

写字 0=0x13、1=0xA5、2047=0x7E，读回 1、0、2047，逐沿检查 A5、13、7E。保持 CE=0 一个周期，地址虽变不计为读。使用实际 Gowin 仿真库验证读输出级数。

[Gowin B-SRAM 指南](https://www.gowinsemi.com/upload/database_doc/6/document/5b5852bfdb1b1.pdf) · [GitHub · Gowin 映射](https://github.com/YosysHQ/yosys/blob/main/techlibs/gowin/brams_map.v)

### 本系列依据

- [Gowin B-SRAM 指南](https://www.gowinsemi.com/upload/database_doc/6/document/5b5852bfdb1b1.pdf)
- [GW1N 系列数据手册](https://www.gowinsemi.com/upload/database_doc/1752/document/695567e1b53d5.pdf)
- [GitHub · Yosys Gowin 声明](https://github.com/YosysHQ/yosys/blob/main/techlibs/gowin/cells_sim.v)
